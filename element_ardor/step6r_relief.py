"""
Etape 6r (limite #103, 2026-12-08) : trajets des couches du relief facon Element Aeolis, apres l'etape 6.

1. POSE. L'etape 6 donne aux points qu'elle genere une hauteur INTERPOLEE depuis le contour (limite #101) : sur une couche
   que le relief deplace, l'interieur reste a la hauteur de l'isosurface sans relief. La passe `step6_on_layer` les pose
   sur la couche AVEC relief (phi = c_j + decalage(x, y)), sur les couches touchees par le relief (toutes si
   `Step6Params.on_layer` est actif).
2. ECRASEMENT ET DEBIT. Epaisseur relative de chaque point : `ReliefLayers.flow` (couche moins la derniere couche
   IMPRIMEE a sa verticale, rapportee a l'ecart nominal). Sous `ReliefLayers.min_ratio`, le point n'est pas imprime : le
   trajet est coupe a la limite (point insere par interpolation lineaire), et les morceaux plus courts que
   `min_piece_length` sont retires. Le rapport est le facteur de debit, porte par `Layer.toolpath_flow` jusqu'a
   l'export. Une couche dont aucun point n'est sous le relief est rendue telle quelle (`toolpath_flow` None : debit 1).
"""
from __future__ import annotations

from dataclasses import dataclass, field, replace

import numpy as np

from core.mesh_types import Layer, ScalarField, TetMesh
from element_ardor import step6_on_layer as on_layer


@dataclass
class CrushReport:
    points: int = 0                    # points sous le relief (colonnes touchees)
    crushed: int = 0                   # dont non imprimes (epaisseur < min_thickness)
    dropped_mm: float = 0.0            # longueur 3D retiree (ecrasee ou morceaux trop courts)
    flow: list = field(default_factory=list)   # p1, p50, p99 du facteur de debit des points imprimes sous le relief


def stage(layers: list[Layer], tet_mesh: TetMesh, scalar_field: ScalarField, relief, every_layer: bool = False,
          min_piece_length: float = 0.4) -> list[Layer]:
    """Etape 6r vue de l'orchestrateur : pose sur la couche avec relief, puis ecrasement et debit, et leurs journaux."""
    only = None if every_layer else {i for i, layer in enumerate(layers) if relief.is_active(layer.isovalue)}
    layers, placed = on_layer.run(layers, tet_mesh, scalar_field, on_layer.OnLayerOptions(), relief=relief, only=only)
    print(f"[main]   relief : {placed.points} point(s) poses sur leur couche (+{placed.inserted} recoupe), "
          f"{placed.unresolved} hors tolerance, {placed.dropped_mm:.0f} mm retires en marche")
    layers, crush = run(layers, relief, min_piece_length)
    flow = ", ".join(f"{x:.2f}" for x in crush.flow) or "-"
    print(f"[main]   relief : {crush.crushed}/{crush.points} point(s) ecrases, {crush.dropped_mm:.0f} mm non imprimes, "
          f"debit p1/p50/p99 {flow}")
    return layers


def run(layers: list[Layer], relief, min_piece_length: float = 0.4) -> tuple[list[Layer], CrushReport]:
    """Couches coupees aux points ecrases, avec leur `toolpath_flow`. Pure : les couches d'entree ne sont pas
    modifiees."""
    report, flows = CrushReport(), []
    out = list(layers)
    for li, layer in enumerate(layers):
        j = None if layer.isovalue is None or not layer.toolpath_2d else relief.plane(float(layer.isovalue))
        frame = _frame(layer) if j is not None else None
        if frame is None:
            continue
        polys = [np.asarray(p, dtype=float) for p in layer.toolpath_2d]
        sizes = [len(p) for p in polys]
        if not sum(sizes) or any(p.ndim != 2 or p.shape[1] < 3 for p in polys if len(p)):
            continue
        origin, u, v, n = frame
        flat = np.concatenate([p[:, :3] for p in polys if len(p)])
        xyz = origin + flat[:, 0:1] * u + flat[:, 1:2] * v + flat[:, 2:3] * n
        touched = relief.columns_touched(xyz[:, :2])
        if not touched.any():
            continue
        flow = np.ones(len(xyz))
        flow[touched] = relief.flow(np.full(int(touched.sum()), j), xyz[touched, :2])
        report.points += int(touched.sum())
        printed = flow >= relief.min_ratio
        report.crushed += int((~printed).sum())
        flows.append(flow[touched & printed])
        cuts = np.cumsum(sizes)[:-1]
        out[li], report.dropped_mm = _cut_layer(layer, polys, np.split(flow - relief.min_ratio, cuts),
                                                np.split(flow, cuts), frame, min_piece_length, report.dropped_mm)
    every = np.concatenate(flows) if flows else np.zeros(0)
    report.flow = [float(x) for x in np.percentile(every, [1, 50, 99])] if len(every) else []
    return out, report


def _frame(layer: Layer):
    origin, u, v = (np.asarray(a, dtype=float) for a in layer.local_frame)
    n = np.cross(u, v)
    if np.linalg.norm(n) < 1e-12:
        return None
    return origin, u, v, n / np.linalg.norm(n)


def _cut_layer(layer: Layer, polys: list, margin: list, flow: list, frame, min_piece_length: float, dropped: float):
    """La couche avec chaque polyligne coupee la ou `margin` (epaisseur - minimum) est negative ; type, couleur et debit
    recopies sur les morceaux. Rend (couche, longueur retiree cumulee)."""
    origin, u, v, n = frame
    new_polys, kinds, colors, flows = [], [], [], []
    for pi, (poly, m, f) in enumerate(zip(polys, margin, flow)):
        pieces = _pieces(poly, m, f)
        full = _length(poly, u, v, n)
        kept = [(p, g) for p, g in pieces if _length(p, u, v, n) >= min_piece_length]
        dropped += full - sum(_length(p, u, v, n) for p, _g in kept)
        for p, g in kept:
            new_polys.append(p)
            flows.append(g)
            if layer.toolpath_kinds is not None:
                kinds.append(layer.toolpath_kinds[pi])
            if layer.segment_colors is not None:
                colors.append(layer.segment_colors[pi])
    extra = {}
    if layer.toolpath_kinds is not None:
        extra["toolpath_kinds"] = kinds
    if layer.segment_colors is not None:
        extra["segment_colors"] = colors
    return replace(layer, toolpath_2d=new_polys, toolpath_flow=flows, **extra), dropped


def _length(poly: np.ndarray, u, v, n) -> float:
    if len(poly) < 2:
        return 0.0
    d = np.diff(poly[:, :3], axis=0)
    return float(np.linalg.norm(d[:, 0:1] * u + d[:, 1:2] * v + d[:, 2:3] * n, axis=1).sum())


def _pieces(poly: np.ndarray, margin: np.ndarray, flow: np.ndarray) -> list:
    """Morceaux imprimes `(points, debit)` d'une polyligne : les points de marge >= 0, coupes a la limite (point insere
    ou la marge, interpolee lineairement, s'annule). Une polyligne fermee coupee est recousue par son point de depart."""
    ok = margin >= 0.0
    if ok.all():
        return [(poly, flow)]
    if not ok.any() or len(poly) < 2:
        return []
    change = np.flatnonzero(ok[:-1] != ok[1:])
    t = (margin[change] / (margin[change] - margin[change + 1]))[:, None]
    at = change + 1
    pts = np.insert(poly, at, poly[change] + (poly[change + 1] - poly[change]) * t, axis=0)
    flw = np.insert(flow, at, flow[change] + (flow[change + 1] - flow[change]) * t[:, 0])
    keep = np.insert(ok, at, True)
    edges = np.flatnonzero(np.diff(np.r_[0, keep.astype(np.int8), 0]))
    runs = [(a, b) for a, b in zip(edges[::2], edges[1::2]) if b - a >= 2]
    closed = len(poly) > 2 and np.allclose(poly[0], poly[-1], atol=1e-9)
    if closed and len(runs) > 1 and runs[0][0] == 0 and runs[-1][1] == len(pts):
        (a, b), (c, d) = runs[-1], runs[0]
        merged = (np.vstack([pts[a:b], pts[c + 1:d]]), np.concatenate([flw[a:b], flw[c + 1:d]]))
        return [merged] + [(pts[x:y], flw[x:y]) for x, y in runs[1:-1]]
    return [(pts[x:y], flw[x:y]) for x, y in runs]
