"""Etape 6b : poser sur leur couche les points generes par l'etape 6 (limite #101).

L'etape 6 donne aux points qu'elle genere (parois interieures, remplissage, ponts) une hauteur hors du plan local
INTERPOLEE depuis les contours de la couche. Sur une couche courbe, l'interieur s'en ecarte : sur death, 53 % des points
de remplissage etaient a plus de 0,3 mm de leur isosurface (p95 1,7 mm). Cette passe deplace chacun de ces points le
long de la normale du repere de sa couche jusqu'a phi = isovaleur de la couche (quelques pas de Newton), en ne touchant
que la 3e colonne (offset) de `Layer.toolpath_2d` : le dessin 2D (u, v) est inchange. La paroi exterieure (contour
lui-meme, exacte, limite #31) n'est jamais deplacee.

Avec le relief facon Aeolis (limite #103, `step6r_relief.py`), la couche visee est celle AVEC relief :
phi = c + decalage(x, y), recalcule a chaque pas de Newton (le point bouge le long de la normale).

Deux garde-fous (`OnLayerOptions`, 2026-12-03) :
- `resample` : un segment droit entre deux points poses sur une couche courbe est une CORDE, qui s'enfonce dans la
  couche precedente ou passe au-dessus du vide. Les trajets sont d'abord recoupes (`max_segment`), puis chaque milieu de
  segment encore a plus de `chord_tolerance` de la couche est insere et pose a son tour.
- `split_steps` : un point que Newton ne sait pas poser (normale presque tangente, deplacement borne) reste a sa hauteur
  interpolee, d'ou une marche dans le trajet. Les segments touchant un tel point, ou dont la pente hors du plan depasse
  `max_step_slope`, ne sont pas imprimes : le trajet est coupe en morceaux.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from scipy.spatial import cKDTree

from core import line_types
from core.mesh_types import Layer, ScalarField, TetMesh


@dataclass(frozen=True)
class OnLayerOptions:
    iterations: int = 4             # pas de Newton
    max_shift: float = 3.0          # mm, deplacement maximal d'un point
    tolerance: float = 0.02         # mm, rapport seulement
    resample: bool = True           # recouper les trajets et poser les milieux de corde
    max_segment: float = 1.0        # mm (dans le plan du repere) avant la pose
    chord_tolerance: float = 0.05   # mm, ecart maximal d'un milieu de segment a la couche
    refine_passes: int = 3
    min_segment: float = 0.1        # mm, on ne recoupe pas en dessous
    split_steps: bool = True        # ne pas imprimer les segments en marche
    drop_tolerance: float = 0.1     # mm, point non pose au-dela
    max_step_slope: float = 2.0     # |d offset| / d(u, v) maximal d'un segment imprime


@dataclass
class OnLayerReport:
    points: int = 0               # points poses (candidats, apres recoupe)
    unresolved: int = 0           # encore a plus de `tolerance` de leur couche apres les pas de Newton
    clamped: int = 0              # deplacement borne par `max_shift`
    median_shift: float = 0.0     # mm
    inserted: int = 0             # points ajoutes par la recoupe
    dropped_mm: float = 0.0       # longueur (plan du repere) des segments retires par `split_steps`


@dataclass
class _Paths:
    """Polylignes candidates, a plat : `owner[i] = (couche, polyligne)`, `polys[i]` (n, C), et par polyligne le repere
    (origine, u, v, normale) et l'isovaleur ; `relief` : `step5r_relief.ReliefLayers` ou None."""
    owner: list
    polys: list
    frames: list
    targets: list
    relief: object = None


def run(layers: list[Layer], tet_mesh: TetMesh, field: ScalarField, options: OnLayerOptions = OnLayerOptions(),
        relief=None, only=None, probe=None) -> tuple[list[Layer], OnLayerReport]:
    """Couches dont les points generes sont poses sur leur isosurface (avec `relief` : sur la couche deplacee). `only` :
    indices des couches a traiter (None : toutes). Pure : les couches d'entree ne sont pas modifiees."""
    report = OnLayerReport()
    paths = _candidates(layers, only)
    paths.relief = relief
    if not paths.polys:
        return list(layers), report
    probe = _Probe(tet_mesh, field) if probe is None else probe
    if options.resample:
        paths.polys = [_densify(p, options.max_segment) for p in paths.polys]
    before = sum(len(p) for p in paths.polys)
    shift, residual = _place(paths, probe, [np.ones(len(p), bool) for p in paths.polys], options)
    total_shift = shift
    if options.resample:
        residual = _refine(paths, probe, residual, options)
    report.inserted = sum(len(p) for p in paths.polys) - before
    flat_res = np.concatenate(residual)
    report.points, report.unresolved = len(flat_res), int((flat_res > options.tolerance).sum())
    report.clamped = int((np.abs(total_shift) >= options.max_shift - 1e-9).sum())
    report.median_shift = float(np.median(np.abs(total_shift))) if len(total_shift) else 0.0
    pieces = [[p] for p in paths.polys]
    if options.split_steps:
        pieces, report.dropped_mm = _split(paths.polys, residual, options)
    return _apply(layers, paths.owner, pieces), report


def _candidates(layers: list[Layer], only=None) -> _Paths:
    paths = _Paths([], [], [], [])
    for li, layer in enumerate(layers):
        if layer.isovalue is None or not layer.toolpath_2d or layer.toolpath_kinds is None:
            continue
        if only is not None and li not in only:
            continue
        origin, u, v = (np.asarray(a, dtype=float) for a in layer.local_frame)
        n = np.cross(u, v)
        if np.linalg.norm(n) < 1e-12:
            continue
        n = n / np.linalg.norm(n)
        for pi, (poly, kind) in enumerate(zip(layer.toolpath_2d, layer.toolpath_kinds)):
            poly = np.asarray(poly, dtype=float)
            if kind in (line_types.WALL_OUTER, line_types.SKIN) or poly.ndim != 2 or poly.shape[1] < 3 or not len(poly):
                continue
            paths.owner.append((li, pi))
            paths.polys.append(poly.copy())
            paths.frames.append((origin, u, v, n))
            paths.targets.append(float(layer.isovalue))
    return paths


def _densify(poly: np.ndarray, max_segment: float) -> np.ndarray:
    """Points ajoutes (interpolation lineaire de toutes les colonnes) pour qu'aucun segment ne depasse `max_segment`
    dans le plan (u, v)."""
    if len(poly) < 2:
        return poly
    length = np.linalg.norm(np.diff(poly[:, :2], axis=0), axis=1)
    cuts = np.maximum(1, np.ceil(length / max_segment).astype(int))
    if (cuts == 1).all():
        return poly
    seg = np.repeat(np.arange(len(length)), cuts)
    t = (np.arange(cuts.sum()) - np.repeat(np.cumsum(cuts) - cuts, cuts)) / cuts[seg]
    out = poly[seg] + (poly[seg + 1] - poly[seg]) * t[:, None]
    return np.vstack([out, poly[-1:]])


def _lift(paths: _Paths, masks: list) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Positions 3D, normales et isovaleurs des points selectionnes par `masks` (une par polyligne)."""
    pos, nrm, tgt = [], [], []
    for poly, (o, u, v, n), c, m in zip(paths.polys, paths.frames, paths.targets, masks):
        q = poly[m]
        pos.append(o + q[:, 0:1] * u + q[:, 1:2] * v + q[:, 2:3] * n)
        nrm.append(np.broadcast_to(n, (len(q), 3)))
        tgt.append(np.full(len(q), c))
    return np.concatenate(pos), np.concatenate(nrm), np.concatenate(tgt)


def _target(paths: _Paths, pos: np.ndarray, base: np.ndarray) -> np.ndarray:
    """Valeur de phi visee aux points `pos` : l'isovaleur `base` de leur couche, plus le decalage du relief a leur
    verticale (limite #103)."""
    if paths.relief is None:
        return base
    out = base.copy()
    for c in np.unique(base):
        m = base == c
        out[m] += paths.relief.offset(float(c), pos[m, :2])
    return out


def _place(paths: _Paths, probe: "_Probe", masks: list, options: OnLayerOptions):
    """Pose (Newton le long de la normale) des points selectionnes ; met a jour leur offset en place. Rend les
    deplacements des points poses et, par polyligne, le residu (mm) des points poses (0 ailleurs, inf si borne)."""
    lifted, normal, base = _lift(paths, masks)
    shift = np.zeros(len(lifted))
    for _ in range(options.iterations):
        at = lifted + shift[:, None] * normal
        phi, grad = probe(at)
        slope = np.einsum("ij,ij->i", grad, normal)
        steep = np.abs(slope) >= 0.2 * np.linalg.norm(grad, axis=1)        # normale presque tangente : pas de pas
        step = np.where(steep, (_target(paths, at, base) - phi) / np.where(steep, slope, 1.0), 0.0)
        shift = np.clip(shift + step, -options.max_shift, options.max_shift)
    at = lifted + shift[:, None] * normal
    phi, grad = probe(at)
    res = np.abs(phi - _target(paths, at, base)) / np.maximum(np.linalg.norm(grad, axis=1), 1e-12)
    res = np.where(np.abs(shift) >= options.max_shift - 1e-9, np.inf, res)  # borne : non pose
    residual, start = [], 0
    for poly, m in zip(paths.polys, masks):
        k = int(m.sum())
        poly[m, 2] += shift[start:start + k]
        r = np.zeros(len(poly))
        r[m] = res[start:start + k]
        residual.append(r)
        start += k
    return shift, residual


def _refine(paths: _Paths, probe: "_Probe", residual: list, options: OnLayerOptions) -> list:
    """Insere et pose les milieux de segment encore a plus de `chord_tolerance` de la couche."""
    for _ in range(options.refine_passes):
        mids = []
        for poly in paths.polys:
            mids.append(0.5 * (poly[1:] + poly[:-1]) if len(poly) > 1 else poly[:0])
        saved = paths.polys
        paths.polys = mids
        pos, _, tgt = _lift(paths, [np.ones(len(m), bool) for m in mids])
        if not len(pos):
            paths.polys = saved
            break
        tgt = _target(paths, pos, tgt)
        phi, grad = probe(pos)
        far = np.abs(phi - tgt) / np.maximum(np.linalg.norm(grad, axis=1), 1e-12) > options.chord_tolerance
        paths.polys = saved
        want, start = [], 0
        for poly, m in zip(saved, mids):
            seg_len = np.linalg.norm(np.diff(poly[:, :2], axis=0), axis=1) if len(poly) > 1 else np.zeros(0)
            want.append(far[start:start + len(m)] & (seg_len > options.min_segment))
            start += len(m)
        if not any(w.any() for w in want):
            break
        new_polys, new_res, masks = [], [], []
        for poly, m, w, r in zip(saved, mids, want, residual):
            at = np.flatnonzero(w) + 1
            new_polys.append(np.insert(poly, at, m[w], axis=0))
            new_res.append(np.insert(r, at, 0.0))
            mask = np.zeros(len(poly) + len(at), bool)
            mask[at + np.arange(len(at))] = True
            masks.append(mask)
        paths.polys = new_polys
        _, placed = _place(paths, probe, masks, options)
        residual = [np.where(mk, p, r) for mk, p, r in zip(masks, placed, new_res)]
    return residual


def _split(polys: list, residual: list, options: OnLayerOptions) -> tuple[list, float]:
    """Morceaux imprimes de chaque polyligne : sans les segments qui touchent un point non pose ni ceux en marche."""
    out, dropped = [], 0.0
    for poly, r in zip(polys, residual):
        if len(poly) < 2:
            out.append([poly])
            continue
        d2 = np.linalg.norm(np.diff(poly[:, :2], axis=0), axis=1)
        bad_pt = r > options.drop_tolerance
        bad = bad_pt[1:] | bad_pt[:-1] | (np.abs(np.diff(poly[:, 2])) > options.max_step_slope * d2 + 0.05)
        if not bad.any():
            out.append([poly])
            continue
        dropped += float(d2[bad].sum())
        pieces, s = [], 0
        for i in np.flatnonzero(bad):
            if i + 1 - s >= 2:
                pieces.append(poly[s:i + 1])
            s = i + 1
        if len(poly) - s >= 2:
            pieces.append(poly[s:])
        out.append(pieces)
    return out, dropped


def _apply(layers: list[Layer], owner: list, pieces: list) -> list[Layer]:
    """Remplace chaque polyligne candidate par ses morceaux (type de ligne et couleur recopies)."""
    out = list(layers)
    by_layer: dict[int, dict[int, list]] = {}
    for (li, pi), parts in zip(owner, pieces):
        by_layer.setdefault(li, {})[pi] = parts
    for li, repl in by_layer.items():
        layer = layers[li]
        polys, kinds, colors = [], [], [] if layer.segment_colors is not None else None
        for pi, (poly, kind) in enumerate(zip(layer.toolpath_2d, layer.toolpath_kinds)):
            parts = repl.get(pi, [np.asarray(poly, dtype=float).copy()])
            polys.extend(parts)
            kinds.extend([kind] * len(parts))
            if colors is not None:
                colors.extend([layer.segment_colors[pi]] * len(parts))
        out[li] = replace(layer, toolpath_2d=polys, toolpath_kinds=kinds,
                          **({"segment_colors": colors} if colors is not None else {}))
    return out


class _Probe:
    """phi et son gradient (P1, constant par tetraedre) aux points : tetraedre, parmi les `neighbours` de centre le plus
    proche, qui contient le mieux le point (plus grande coordonnee barycentrique minimale), extrapole sinon. Meme regle
    que `step5e_surface_levels.phi_at`, qui ne rend pas le tetraedre."""

    def __init__(self, tet_mesh: TetMesh, field: ScalarField, neighbours: int = 8, chunk: int = 150_000):
        self.tets = np.asarray(tet_mesh.tet_vertices, dtype=float)[np.asarray(tet_mesh.tetrahedra)]
        self.index = np.asarray(tet_mesh.tetrahedra)
        self.values = np.asarray(field.values, dtype=float)
        # gradient des VALEURS (P1) : `field.gradient` peut porter un autre champ (axe de tete, couches conformes)
        edges = self.tets[:, 1:] - self.tets[:, :1]
        rise = self.values[self.index[:, 1:]] - self.values[self.index[:, :1]]
        ok = np.abs(np.linalg.det(edges)) > 1e-15
        self.gradient = np.zeros((len(edges), 3))
        self.gradient[ok] = np.linalg.solve(edges[ok], rise[ok][..., None])[..., 0]
        self.tree = cKDTree(self.tets.mean(axis=1))
        self.neighbours, self.chunk = neighbours, chunk

    def __call__(self, points: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        phi, grad = np.empty(len(points)), np.empty((len(points), 3))
        for s in range(0, len(points), self.chunk):
            p = points[s:s + self.chunk]
            idx = self.tree.query(p, k=self.neighbours, workers=-1)[1].reshape(len(p), -1)
            a = self.tets[idx, 0]
            m = np.stack([self.tets[idx, 1] - a, self.tets[idx, 2] - a, self.tets[idx, 3] - a], axis=-1)
            rhs = p[:, None, :] - a
            size = np.linalg.norm(m, axis=-2).max(-1)
            flat = np.abs(np.linalg.det(m)) <= 1e-9 * np.maximum(size, 1e-12) ** 3
            m = np.where(flat[..., None, None], np.eye(3), m)              # jamais retenu ci-dessous
            lam = np.linalg.solve(m, rhs[..., None])[..., 0]
            bary = np.concatenate([1.0 - lam.sum(-1, keepdims=True), lam], axis=-1)
            best = np.argmax(np.where(flat, -np.inf, np.nan_to_num(bary.min(-1), nan=-np.inf)), axis=1)
            rows = np.arange(len(p))
            tet = idx[rows, best]
            phi[s:s + self.chunk] = (bary[rows, best] * self.values[self.index[tet]]).sum(-1)
            grad[s:s + self.chunk] = self.gradient[tet]
        return phi, grad


def stage(layers: list[Layer], tet_mesh: TetMesh, field: ScalarField,
          options: OnLayerOptions = OnLayerOptions()) -> list[Layer]:
    """Etape 6b vue de l'orchestrateur : la passe et sa ligne de journal."""
    layers, report = run(layers, tet_mesh, field, options)
    print(f"[main]   points poses sur leur couche : {report.points} (+{report.inserted} recoupe), deplacement median "
          f"{report.median_shift:.3f} mm, {report.unresolved} hors tolerance, {report.clamped} bornes, "
          f"{report.dropped_mm:.0f} mm retires en marche")
    return layers
