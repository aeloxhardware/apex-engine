"""
Etape 5r (limite #103, 2026-12-08) : relief facon Element Aeolis sur les couches de la chaleur.

Une couche d'Ardor est l'isosurface phi = c_i du champ de chaleur. Le relief d'Element Aeolis (`element_aeolis/relief.py`)
fait epouser chaque dessus par une PEAU de couches paralleles et ECRASE (epaisseur nulle) les couches du dessous au lieu
de les tordre : la peau EST le lissage, sans passe rapportee ni boucle de collisions (`element_ardor/skin/`, plus de
200 s sur un Benchy).

Le relief raisonne en plans regulierement espaces. Il est calcule ici dans l'espace redresse (x, y, w), ou w(phi) envoie
les isovaleurs de l'etape 5 sur des plans P_j espaces de la hauteur de couche (interpolation lineaire par morceaux,
exacte aux isovaleurs, prolongee lineairement au-dela). La couche j devient psi_j = c_j avec
psi_j = phi - (F_j(x, y) - c_j) et F_j = w^-1(P_j + delta_j(x, y)), la valeur de phi de la couche a la verticale de
(x, y). Seuls sont suivis les dessus ou grad(phi) est a moins de `vertical_tilt_deg` de la verticale : la ou le champ
fait avancer les couches de cote, la couche suivante n'est pas au-dessus du meme (x, y) et le modele d'Aeolis ne vaut
plus (limite #92 : sans ce filtre, -15 % de volume sur l-triple).

Epaisseur relative d'un point de la couche j : (F_j - F_d) / (c_j - c_{j-1}), ou d est la derniere couche IMPRIMEE
sous lui a la meme verticale (l'epaisseur dans l'espace redresse, divisee par la hauteur de couche). Une couche sous
`min_thickness` / hauteur n'est pas imprimee ; sa tranche revient a la suivante, comme chez Aeolis. Le debit est regle
par ce rapport : 1 hors du relief, la sortie de l'etape 6 y est donc inchangee. Consomme par les etapes 5 (`step5_layers.run`), 5e et 6r (`step6_relief.py`).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field, replace
from typing import Optional

import numpy as np
import trimesh
from scipy.spatial import cKDTree

from core import _cpp
from core.mesh_types import MachineProfile, MeshData, ScalarField, TetMesh
from element_aeolis.relief import Relief, build_relief
from element_ardor.step5e_surface_levels import phi_at

_TOUCH = 1e-4        # |delta| (mm) au-dela duquel un plan est touche par le relief
_FAR = 1e3           # prolongement lineaire de w(phi) au-dela des isovaleurs, en pas
_EDGE_CELLS = 2.0     # arete maximale de la surface deformee, en cellules du relief (voir `build`)
FALLBACK_RADIUS = 1.0  # mm : faces de la surface lissees en dernier recours autour des points `ReliefLayers.fallback`


@dataclass(frozen=True)
class ReliefParams:
    """Relief facon Aeolis (limite #103). `PipelineParams.relief = None` : couches = isosurfaces de la chaleur."""
    # pente maximale des raccords ; les dessus suivis restent plafonnes a 45 deg (`_FOLLOW_ANGLE_DEG` d'Aeolis). A 45,
    # le raccord entre la peau du plat-bord et la bitte d'un Benchy s'etalait sur 1,8 mm du bastingage, en eventail de
    # bouts de parois ; a 70, comme Aeolis le permet, il reste dans la bitte (limite #103, 2026-12-10)
    angle_deg: float = 70.0
    reach: Optional[float] = None    # amplitude maximale (mm) ; None : longueur de buse du profil (`toolhead_envelope`)
    cell: float = 0.25               # cellule de la grille du relief (mm)
    vertical_tilt_deg: float = 20.0  # dessus suivis seulement si grad(phi) est a moins de cet angle de la verticale
    min_thickness: float = 0.1       # epaisseur sous laquelle une couche est ecrasee et non imprimee (mm)


@dataclass
class ReliefLayers:
    """Relief calcule pour un champ : plans, isovaleurs et delta de chaque plan."""
    iso: np.ndarray                  # isovaleur (phi) de chaque plan ; au-dela des isovaleurs de l'etape 5 : prolongees
    planes: np.ndarray               # centre P_j de chaque plan dans l'espace redresse (mm)
    relief: Relief                   # delta du plan j : `relief.at(j + 1)`
    active: np.ndarray               # (plans,) plan touche par le relief
    touched: np.ndarray              # (ny, nx) noeud ou au moins un plan est touche
    w_iso: np.ndarray                # noeuds de w <- phi, prolonges de `_FAR` pas de chaque cote
    w_planes: np.ndarray
    min_thickness: float
    base_count: int                  # isovaleurs de l'etape 5 (les plans suivants sont au-dessus du champ)
    w_top: float = np.inf            # w du sommet du champ : un plan dont la couche reste au-dessus est vide
    # points (centres de faces, mm) des dessus que le relief n'epouse pas (champ penche dessous) : DERNIER RECOURS, le
    # lissage (creusement puis peau, `element_ardor/skin`) y est applique seul (`main._toolpath2d_stage`)
    fallback: np.ndarray = field(default_factory=lambda: np.zeros((0, 3)))

    def plane(self, isovalue: float) -> Optional[int]:
        """Indice du plan de l'isovaleur, None si elle n'en est pas une (couche hors relief)."""
        j = int(np.clip(np.searchsorted(self.iso, isovalue), 1, len(self.iso) - 1))
        j = j if abs(self.iso[j] - isovalue) < abs(self.iso[j - 1] - isovalue) else j - 1
        step = float(self.iso[min(j + 1, len(self.iso) - 1)] - self.iso[max(j - 1, 0)]) or 1.0
        return j if abs(float(self.iso[j]) - isovalue) <= 1e-9 * max(abs(step), 1.0) else None

    def is_active(self, isovalue: Optional[float]) -> bool:
        j = None if isovalue is None else self.plane(float(isovalue))
        return j is not None and bool(self.active[j])

    def isovalues(self, base: np.ndarray) -> np.ndarray:
        """Isovaleurs de l'etape 5 plus celles des plans au-dessus du champ que le relief fait redescendre dans la
        piece (la couche de tete d'un dessus est le plan le plus proche de son sommet, parfois au-dessus de max phi).
        Un plan dont la couche reste partout au-dessus du sommet du champ est vide : pas extrait."""
        lowest = self.planes + self.relief.d.reshape(len(self.planes), -1).min(axis=1)
        above = np.flatnonzero(self.active & (lowest < self.w_top))
        return np.concatenate([np.asarray(base, dtype=float), self.iso[above[above >= self.base_count]]])

    def phi_of(self, j: int, xy: np.ndarray, where: Optional[tuple] = None) -> np.ndarray:
        """F_j : valeur de phi de la couche j a la verticale des points (x, y)."""
        loc = self.relief.locate(xy[:, 0], xy[:, 1]) if where is None else where
        w = self.planes[j] + self.relief.at(j + 1, where=loc)
        return np.interp(w, self.w_planes, self.w_iso)

    def offset(self, isovalue: float, xy: np.ndarray) -> np.ndarray:
        """F_j - c_j aux points : 0 hors du relief."""
        j = self.plane(float(isovalue))
        if j is None or not self.active[j]:
            return np.zeros(len(xy))
        return self.phi_of(j, xy) - self.iso[j]

    def columns_touched(self, xy: np.ndarray) -> np.ndarray:
        """Points dont la verticale traverse le relief (un des quatre noeuds voisins touche)."""
        ix, iy, _tx, _ty = self.relief.locate(xy[:, 0], xy[:, 1])
        t = self.touched
        return t[iy, ix] | t[iy, ix + 1] | t[iy + 1, ix] | t[iy + 1, ix + 1]

    def flow(self, j_pt: np.ndarray, xy: np.ndarray) -> np.ndarray:
        """Epaisseur RELATIVE des points des plans `j_pt` en (x, y) : (F_j - F_d) / (c_j - c_{j-1}), d = derniere couche
        imprimee dessous a la meme verticale ; 1 hors du relief. C'est le facteur de debit ; sous `min_ratio`, la couche
        n'est pas imprimee (ecrasee). Relative et non en mm : le champ de la chaleur amincit deja certaines couches
        (|grad phi| varie) et le moteur les imprime au debit nominal ; un critere en mm couperait ces couches au bord du
        relief seulement."""
        j_pt = np.asarray(j_pt, dtype=int)
        gap = self._nominal(j_pt)
        sub = np.flatnonzero(self.columns_touched(xy))
        if len(sub):
            gap[sub] = self._greedy(j_pt[sub], xy[sub])
        return gap / self._nominal(j_pt)

    def _nominal(self, j: np.ndarray) -> np.ndarray:
        """c_j - c_{j-1} (pour j = 0 : c_1 - c_0)."""
        return np.where(j == 0, self.iso[1] - self.iso[0], self.iso[j] - self.iso[np.maximum(j - 1, 0)])

    @property
    def min_ratio(self) -> float:
        """Epaisseur relative sous laquelle une couche est ecrasee : `min_thickness` / hauteur de couche."""
        return self.min_thickness / self.h

    def _greedy(self, j_pt: np.ndarray, xy: np.ndarray) -> np.ndarray:
        """F_j - F_d de chaque point : couches imprimees de bas en haut a sa verticale, une couche d'epaisseur relative
        sous `min_ratio` n'etant pas imprimee."""
        where = self.relief.locate(xy[:, 0], xy[:, 1])
        last = np.full(len(xy), self.iso[0] - (self.iso[1] - self.iso[0]))
        out = np.zeros(len(xy))
        for j in range(int(j_pt.max()) + 1):
            f = self.phi_of(j, xy, where) if self.active[j] else np.full(len(xy), self.iso[j])
            gap = f - last
            mine = j_pt == j
            out[mine] = gap[mine]
            floor = self.min_ratio * float(self._nominal(np.array([j]))[0])
            last = np.where((gap >= floor) & (j_pt > j), f, last)
        return out

    def crushed_nodes(self) -> np.ndarray:
        """(plans, ny, nx) : noeud de la grille du relief ou la couche est ecrasee (meme regle que `flow`, aux noeuds)."""
        return self.crush_margin() < 0

    def crush_margin(self) -> np.ndarray:
        """(plans, ny, nx) : epaisseur de la couche au noeud moins le seuil d'ecrasement (meme regle que `flow`) ;
        negative = ecrasee. Continue entre les noeuds : sa ligne de niveau 0 borne la zone ecrasee sans l'escalier
        des cases de la grille. +inf hors du relief."""
        out = np.full(self.relief.d.shape, np.inf)
        t = self.touched
        last = np.full(int(t.sum()), self.iso[0] - (self.iso[1] - self.iso[0]))
        for j in range(len(self.planes)):
            f = (np.interp(self.planes[j] + self.relief.d[j][t], self.w_planes, self.w_iso) if self.active[j]
                 else np.full(len(last), self.iso[j]))
            margin = f - last - self.min_ratio * float(self._nominal(np.array([j]))[0])
            out[j][t] = margin
            last = np.where(margin >= 0, f, last)
        return out

    def displaced_loops(self, layers: list) -> set:
        """Boucles (couche, boucle) que le relief deplace : leur contour n'est plus une ligne de niveau de phi (etape 5e
        sans objet)."""
        out = set()
        for k, layer in enumerate(layers):
            if not self.is_active(layer.isovalue):
                continue
            for j, loop in enumerate(layer.contour_3d):
                loop = np.asarray(loop, dtype=float)
                if len(loop) and np.abs(self.offset(layer.isovalue, loop[:, :2])).max() > _TOUCH * self._step() / self.h:
                    out.add((k, j))
        return out

    def context(self, ctx, isovalue: float):
        """Contexte d'extraction de l'etape 5 pour la couche `isovalue` (`extraction_context`)."""
        return extraction_context(ctx, self, isovalue)

    def _step(self) -> float:
        return float(np.median(np.diff(self.iso)))

    @property
    def h(self) -> float:
        return float(self.planes[1] - self.planes[0])


def stage(params: ReliefParams, tet_mesh: TetMesh, mesh_data: MeshData, field: ScalarField, layer_params,
          machine_profile: Optional[MachineProfile]) -> Optional[ReliefLayers]:
    """Etape 5r vue de l'orchestrateur : relief des isovaleurs de l'etape 5 (`LayerParams` = `layer_params`), et son
    journal."""
    from element_ardor.step5_layers import isovalues
    if reach(params, machine_profile) is None:
        print("[main]   relief : longueur de buse inconnue (ni ReliefParams.reach, ni toolhead_envelope.nozzle_length "
              "dans le profil de la machine), relief desactive")
        return None
    relief = build(tet_mesh, mesh_data, field, isovalues(field, tet_mesh, layer_params),
                   layer_params.layer_height_base, params, machine_profile)
    if relief is None:
        print("[main]   relief : aucun dessus suivi, couches = isosurfaces de la chaleur")
        return None
    d = relief.relief.d
    thick = np.diff(np.concatenate([np.zeros((1,) + d.shape[1:]), d]), axis=0) + relief.h   # espace redresse
    cells = np.abs(d) > _TOUCH
    print(f"[main]   relief : {int(relief.active.sum())} plan(s) touche(s), {relief.relief.patches} dessus suivi(s), "
          f"{float((thick[cells] < params.min_thickness).mean()) if cells.any() else 0.0:.0%} des cellules deplacees "
          f"ecrasees")
    return relief


def build(tet_mesh: TetMesh, mesh_data: MeshData, field: ScalarField, isovalues: np.ndarray, layer_height: float,
          params: ReliefParams, machine_profile: Optional[MachineProfile]) -> Optional[ReliefLayers]:
    """Relief des couches d'isovaleurs `isovalues` (etape 5) ; None si aucun dessus n'est suivi."""
    amplitude = reach(params, machine_profile)
    iso = np.unique(np.asarray(isovalues, dtype=float))
    if amplitude is None or len(iso) < 2:
        return None
    h = float(layer_height)
    step = float(np.median(np.diff(iso)))
    extra = int(math.ceil(amplitude / h)) + 2
    iso_all = np.concatenate([iso, iso[-1] + step * np.arange(1, extra + 1)])
    planes = iso[0] * h / step + h * np.arange(len(iso_all))
    w_iso = np.concatenate([[iso_all[0] - _FAR * step], iso_all, [iso_all[-1] + _FAR * step]])
    w_planes = np.concatenate([[planes[0] - _FAR * h], planes, [planes[-1] + _FAR * h]])
    # surface subdivisee (aretes <= `_EDGE_CELLS` cellules) : phi n'est connu qu'aux sommets, et un grand triangle plat
    # (toit de cabine d'un Benchy) perdait le dome de phi entre ses bords, donc la cible du relief (anneaux sur le toit)
    vertices, faces = trimesh.remesh.subdivide_to_size(np.asarray(mesh_data.vertices, dtype=float),
                                                       np.asarray(mesh_data.faces), _EDGE_CELLS * params.cell)
    w_v =np.interp(phi_at(vertices, tet_mesh, field), w_iso, w_planes)
    warped = trimesh.Trimesh(np.c_[vertices[:, :2], w_v], faces, process=False)
    lo, hi = vertices[:, :2].min(axis=0) - 1.0, vertices[:, :2].max(axis=0) + 1.0
    grid = (np.arange(lo[0], hi[0] + params.cell, params.cell), np.arange(lo[1], hi[1] + params.cell, params.cell))
    followable = vertical_faces(tet_mesh, field, vertices, faces, params.vertical_tilt_deg)
    rel = build_relief(warped, grid, planes + 0.5 * h, params.angle_deg, amplitude, params.min_thickness,
                       followable=followable)
    amp = np.abs(rel.d)
    active = amp.reshape(len(planes), -1).max(axis=1) > _TOUCH
    if not active.any():
        return None
    return ReliefLayers(iso=iso_all, planes=planes, relief=rel, active=active, touched=amp.max(axis=0) > _TOUCH,
                        w_iso=w_iso, w_planes=w_planes, min_thickness=params.min_thickness, base_count=len(iso),
                        w_top=float(np.interp(float(np.max(field.values)), w_iso, w_planes)),
                        fallback=(vertices[faces[rel.unfollowed]].mean(axis=1) if rel.unfollowed is not None
                                  else np.zeros((0, 3))))


def reach(params: ReliefParams, machine_profile: Optional[MachineProfile]) -> Optional[float]:
    """Amplitude du relief (mm) : `params.reach`, sinon la longueur de buse du profil de la machine ; None si inconnue."""
    value = params.reach
    if value is None and machine_profile is not None and machine_profile.toolhead_envelope:
        value = machine_profile.toolhead_envelope.get("nozzle_length")
    return float(value) if value is not None and float(value) > 0.0 else None


def vertical_faces(tet_mesh: TetMesh, field: ScalarField, vertices: np.ndarray, faces: np.ndarray,
                   tilt_deg: float) -> np.ndarray:
    """Faces de la surface ou grad(phi) (P1, recalcule depuis les VALEURS : `field.gradient` peut porter un autre champ)
    est a moins de `tilt_deg` de la verticale, au tetraedre le plus proche du centre de la face."""
    tets = np.asarray(tet_mesh.tetrahedra)
    tv = np.asarray(tet_mesh.tet_vertices, dtype=float)
    grad = values_gradient(tv, tets, np.asarray(field.values, dtype=float))
    centres = tv[tets].mean(axis=1)
    near = cKDTree(centres).query(vertices[faces].mean(axis=1), workers=-1)[1]
    g = grad[near]
    return g[:, 2] >= math.cos(math.radians(tilt_deg)) * np.linalg.norm(g, axis=1)


def values_gradient(tv: np.ndarray, tets: np.ndarray, values: np.ndarray) -> np.ndarray:
    """Gradient P1 de `values` par tetraedre (0 sur un tetraedre plat)."""
    edges = tv[tets[:, 1:]] - tv[tets[:, :1]]
    rise = values[tets[:, 1:]] - values[tets[:, :1]]
    ok = np.abs(np.linalg.det(edges)) > 1e-15
    out = np.zeros((len(tets), 3))
    out[ok] = np.linalg.solve(edges[ok], rise[ok][..., None])[..., 0]
    return out


def extraction_context(ctx, relief: ReliefLayers, isovalue: float):
    """Contexte d'extraction de l'etape 5 pour une couche touchee : psi = phi - (F_j - c_j) aux sommets du maillage
    tetraedrique, meme isovaleur (l'ordre des couches ne change pas). Le gradient (repere local) reste celui de phi."""
    tv = np.asarray(ctx.tet_mesh.tet_vertices, dtype=float)
    psi = np.asarray(ctx.scalar_field.values, dtype=float) - relief.offset(isovalue, tv[:, :2])
    per = psi[np.asarray(ctx.tet_mesh.tetrahedra)]
    native = None
    if ctx.native_extractor is not None:
        native = _cpp.module().IsosurfaceExtractor(np.ascontiguousarray(tv),
                                                   np.ascontiguousarray(ctx.tet_mesh.tetrahedra, dtype=np.int64),
                                                   np.ascontiguousarray(psi, dtype=float))
    return replace(ctx, scalar_field=replace(ctx.scalar_field, values=psi), tet_min=per.min(axis=1),
                   tet_max=per.max(axis=1), native_extractor=native)
