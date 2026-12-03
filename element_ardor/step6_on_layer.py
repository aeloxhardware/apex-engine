"""Etape 6b : poser sur leur couche les points generes par l'etape 6 (limite #101).

L'etape 6 donne aux points qu'elle genere (parois interieures, remplissage, ponts) une hauteur hors du plan local
INTERPOLEE depuis les contours de la couche. Sur une couche courbe, l'interieur s'en ecarte : sur death, 53 % des points
de remplissage etaient a plus de 0,3 mm de leur isosurface (p95 1,7 mm), et ces points faisaient 78 % de la matiere
flottante. Cette passe deplace chacun de ces points le long de la normale du repere de sa couche jusqu'a phi = isovaleur
de la couche (quelques pas de Newton), en ne touchant que la 3e colonne (offset) de `Layer.toolpath_2d` : (u, v) et
donc le dessin 2D sont inchanges. La paroi exterieure (contour lui-meme, exacte, limite #31) n'est jamais deplacee.
"""
from __future__ import annotations

from dataclasses import dataclass, replace

import numpy as np
from scipy.spatial import cKDTree

from core import line_types
from core.mesh_types import Layer, ScalarField, TetMesh


@dataclass
class OnLayerReport:
    points: int = 0               # points deplaces (candidats)
    unresolved: int = 0           # encore a plus de `tolerance` de leur couche apres les pas de Newton
    clamped: int = 0              # deplacement borne par `max_shift`
    median_shift: float = 0.0     # mm


def run(layers: list[Layer], tet_mesh: TetMesh, field: ScalarField, iterations: int = 4, max_shift: float = 3.0,
        tolerance: float = 0.02) -> tuple[list[Layer], OnLayerReport]:
    """Couches dont les points generes sont poses sur leur isosurface. Pure : les couches d'entree ne sont pas
    modifiees. `max_shift` (mm) borne le deplacement total d'un point ; `tolerance` (mm) ne sert qu'au rapport."""
    report = OnLayerReport()
    rows = _candidates(layers)
    if rows is None:
        return list(layers), report
    lifted, normal, target, owner = rows
    probe = _Probe(tet_mesh, field)
    shift = np.zeros(len(lifted))
    for _ in range(iterations):
        phi, grad = probe(lifted + shift[:, None] * normal)
        slope = np.einsum("ij,ij->i", grad, normal)
        steep = np.abs(slope) >= 0.2 * np.linalg.norm(grad, axis=1)        # normale presque tangente : pas de pas
        step = np.where(steep, (target - phi) / np.where(steep, slope, 1.0), 0.0)
        shift = np.clip(shift + step, -max_shift, max_shift)
    phi, grad = probe(lifted + shift[:, None] * normal)
    residual = np.abs(phi - target) / np.maximum(np.linalg.norm(grad, axis=1), 1e-12)
    report.points, report.unresolved = len(lifted), int((residual > tolerance).sum())
    report.clamped = int((np.abs(shift) >= max_shift - 1e-9).sum())
    report.median_shift = float(np.median(np.abs(shift))) if len(shift) else 0.0
    return _apply(layers, owner, shift), report


def _candidates(layers: list[Layer]):
    """Points a poser : (positions 3D, normale du repere, isovaleur, (couche, polyligne, debut, fin))."""
    lifted, normal, target, owner = [], [], [], []
    for li, layer in enumerate(layers):
        if layer.isovalue is None or not layer.toolpath_2d or layer.toolpath_kinds is None:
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
            lifted.append(origin + poly[:, 0:1] * u + poly[:, 1:2] * v + poly[:, 2:3] * n)
            normal.append(np.broadcast_to(n, (len(poly), 3)))
            target.append(np.full(len(poly), float(layer.isovalue)))
            owner.append((li, pi, len(poly)))
    if not lifted:
        return None
    return np.concatenate(lifted), np.concatenate(normal), np.concatenate(target), owner


def _apply(layers: list[Layer], owner: list, shift: np.ndarray) -> list[Layer]:
    out = list(layers)
    paths = {}
    start = 0
    for li, pi, count in owner:
        if li not in paths:
            paths[li] = [np.asarray(p, dtype=float).copy() for p in layers[li].toolpath_2d]
        paths[li][pi][:, 2] += shift[start:start + count]
        start += count
    for li, polys in paths.items():
        out[li] = replace(layers[li], toolpath_2d=polys)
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


def stage(layers: list[Layer], tet_mesh: TetMesh, field: ScalarField) -> list[Layer]:
    """Etape 6b vue de l'orchestrateur : la passe et sa ligne de journal."""
    layers, report = run(layers, tet_mesh, field)
    print(f"[main]   points poses sur leur couche : {report.points}, deplacement median {report.median_shift:.3f} mm, "
          f"{report.unresolved} hors tolerance, {report.clamped} bornes")
    return layers
