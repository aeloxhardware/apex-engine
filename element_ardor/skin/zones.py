"""
P2 sur la voie chaleur : quelles faces de la surface d'origine peuvent recevoir une couche de lissage ?

Meme principe que `pipeline/bird/skin/zones.py` (branche `bird_old`) : la matiere imprimee au moment t est
{phi <= phi(t)} (croissante, car les couches sont les isosurfaces de phi, ordonnees par isovaleur) ; une face est
retenue si la vraie tete, posee sur elle la buse vers -n, n'entre ni dans le plateau ni dans la piece avant que la
face soit portee. Ici phi est celui de la methode de la chaleur (`ScalarField.values`) et les isovaleurs sont celles
des couches de l'etape 5.

Statuts : 0 retenue, 1 inatteignable (tete a plus de `head_tolerance_deg` de la normale), 2 collision plateau,
3 collision objet, 4 contact plateau, 7 sans marches (face que les couches ne decoupent pas en escalier : paroi
parallele a la direction de croissance, ou dessus parallele aux couches).

Accessibilite (2026-11-19) : grille de phi et faces representatives (`access.py`), au lieu de localiser chaque point
de la tete dans les tetraedres pour chaque face.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

import numpy as np
import trimesh
from scipy.spatial import cKDTree

from core.mesh_types import MachineProfile, ScalarField, TetMesh
from element_ardor.skin import access
from element_ardor.step8_machine_toolpath import (
    Step8Params, _RawPoint, _resolve_all_axis_angles, _resolve_all_axis_angles_coupled,
)
from element_ardor.step9_collision_sim import CollisionSimParams, _filter_nozzle_contact_zone, _surface_sample_points

NOZZLE_WIDTH = 0.4
STATUS_RETAINED, STATUS_UNREACHABLE, STATUS_PLATE, STATUS_OBJECT, STATUS_PLATE_CONTACT = 0, 1, 2, 3, 4
STATUS_NAMES = {0: "retenue", 1: "inatteignable", 2: "collision plateau", 3: "collision objet", 4: "contact plateau"}
STATUS_NO_STEPS = 7
STATUS_NAMES[STATUS_NO_STEPS] = "sans marches"
PLATE_CONTACT_TOL = 1e-3
FACE_BATCH = 64


@dataclass
class SkinZoneParams:
    max_edge: float = 5.0 * NOZZLE_WIDTH     # subdivision de la surface analysee (mm)
    head_tolerance_deg: float = 45.0         # ecart maximal tete / normale (decision provisoire, comme Bird)
    head_sample_spacing: float = 5.0         # comme l'etape 9
    face_batch: int = FACE_BATCH
    # faces en escalier : angle entre la normale (vers l'exterieur) et la direction de croissance des couches (grad
    # phi) dans [stair_min_deg, stair_max_deg]. En dessous, la face est parallele aux couches (un dessus plat, deja
    # lisse) ; au-dessus, la marche laissee par une couche d'epaisseur h vaut h.cos(angle), negligeable. None : toutes
    # les faces sont candidates (comportement d'avant le 2026-11-19).
    stair_min_deg: Optional[float] = 2.0
    stair_max_deg: Optional[float] = 80.0
    access_cell: float = 0.5                 # pas de la grille de phi de l'accessibilite (mm)
    # deg : axe de la tete des passes de lissage (`tool_directions`) ; None : selon la normale (avant le 2026-12-01)
    contact_deg: Optional[float] = None
    group_cell: float = 1.0                  # cellule des groupes de faces evalues ensemble (mm)


@dataclass(frozen=True)
class ZoneSampling:
    """Echantillonnage et execution de `compute` : `face_sample` (nombre de faces evaluees, None = toutes),
    `seed` de l'echantillon, `surface` (sommets, faces) imposee, `workers` (processus)."""
    face_sample: Optional[int] = None
    seed: int = 0
    surface: object = None
    workers: Optional[int] = None    # sans effet depuis le 2026-11-19 (accessibilite sur grille, un processus)
    # (points (N, 3), rayon) : faces jamais lissees a moins du rayon de ces points (grandes surfaces deja conformes,
    # `element_ardor/step4_conform.py`, et leur bord). None : aucune.
    clear_of: object = None
    # (points (N, 3), rayon) : SEULES les faces a moins du rayon de ces points sont lissees (dernier recours du relief
    # facon Aeolis : dessus que le relief n'epouse pas, limite #103). None : toutes.
    only_near: object = None


@dataclass
class SkinZones:
    vertices: np.ndarray        # (V,3) surface re-decoupee
    faces: np.ndarray           # (F,3)
    normals: np.ndarray         # (F,3) vers l'exterieur
    areas: np.ndarray           # (F,)
    status: np.ndarray          # (F,) int8
    moment: np.ndarray          # (F,) rang de la couche porteuse
    deviation_deg: np.ndarray   # (F,) ecart tete / normale (pire de centre + sommets) ; 0 si non evalue
    evaluated: np.ndarray       # (F,) bool : faces dont le statut a ete calcule
    angles: Optional[np.ndarray] = None       # (F, axes) angles de tete (buse vers -n)
    last_access: Optional[np.ndarray] = None  # (F,) dernier moment accessible ; -1 = bloquee des le debut
    phi: Optional[np.ndarray] = None          # (V,) phi aux sommets de la surface
    isovalues: Optional[np.ndarray] = None

    @property
    def retained(self) -> np.ndarray:
        return np.flatnonzero(self.status == STATUS_RETAINED)


def boundary_faces(tetrahedra: np.ndarray) -> np.ndarray:
    """Faces triangulaires n'appartenant qu'a un tetraedre."""
    quads = np.concatenate([tetrahedra[:, [0, 1, 2]], tetrahedra[:, [0, 1, 3]], tetrahedra[:, [0, 2, 3]],
                            tetrahedra[:, [1, 2, 3]]])
    key = np.sort(quads, axis=1)
    _u, first, counts = np.unique(key, axis=0, return_index=True, return_counts=True)
    return quads[first[counts == 1]]


def barycentric(points: np.ndarray, tets: np.ndarray) -> np.ndarray:
    a = tets[:, 0]
    m = np.stack([tets[:, 1] - a, tets[:, 2] - a, tets[:, 3] - a], axis=2)
    with np.errstate(all="ignore"):
        w = np.linalg.solve(m, (points - a)[..., None])[..., 0]
    return np.concatenate([1 - w.sum(axis=1, keepdims=True), w], axis=1)


class PrintedSolid:
    """La piece avec, en chaque point, sa valeur phi : la matiere imprimee a l'instant t est {phi <= phi(t)}."""

    def __init__(self, tet_vertices, tetrahedra, phi_nodes, k: int = 16):
        self.tets = tet_vertices[tetrahedra]
        self.phi = phi_nodes[tetrahedra]
        self.tree = cKDTree(self.tets.mean(axis=1))
        self.k = k
        self.reach = float(np.linalg.norm(self.tets - self.tets.mean(axis=1, keepdims=True), axis=2).max())
        self.lo, self.hi = tet_vertices.min(axis=0), tet_vertices.max(axis=0)
        self.tolerance = -1e-9

    def phi_at(self, points: np.ndarray) -> np.ndarray:
        """phi aux points (NaN hors de la piece)."""
        out = np.full(len(points), np.nan)
        idx_box = np.flatnonzero(np.all((points >= self.lo) & (points <= self.hi), axis=1))
        if not len(idx_box):
            return out
        dist, cand = self.tree.query(points[idx_box], k=self.k)
        pending = dist[:, 0] <= self.reach
        for j in range(self.k):
            idx = np.flatnonzero(pending)
            if not len(idx):
                break
            t = cand[idx, j]
            bary = barycentric(points[idx_box[idx]], self.tets[t])
            inside = bary.min(axis=1) >= self.tolerance
            hit = idx[inside]
            out[idx_box[hit]] = np.einsum("nv,nv->n", bary[inside], self.phi[t[inside]])
            pending[hit] = False
        return out


def rotation_matrices(angles_deg: np.ndarray, axes) -> np.ndarray:
    """(F,3,3), meme composition que `step9._positioned_toolhead_vertices` (axe le plus interne d'abord)."""
    total = np.tile(np.eye(3), (len(angles_deg), 1, 1))
    for i, spec in reversed(list(enumerate(axes))):
        k = np.asarray(spec.axis, float)
        k = k / np.linalg.norm(k)
        kx = np.array([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]])
        a = np.radians(angles_deg[:, i])[:, None, None]
        total = (np.eye(3) + np.sin(a) * kx + (1 - np.cos(a)) * (kx @ kx)) @ total
    return total


def surface_mesh(tet_mesh: TetMesh, solid: PrintedSolid, max_edge: float, surface=None):
    """Surface du volume re-decoupee a `max_edge`, normales sortantes : (vertices, faces, normals, areas, centers).
    `surface` : (vertices, faces) de la surface d'origine (`MeshData`) ; sinon la frontiere des tetraedres, bien plus
    fine pres du plateau (raffinement local) donc beaucoup plus de faces a evaluer."""
    if surface is not None:
        surf_v, faces = trimesh.remesh.subdivide_to_size(np.asarray(surface[0], dtype=float),
                                                        np.asarray(surface[1], dtype=np.int64), max_edge)
    else:
        surf_v, faces = trimesh.remesh.subdivide_to_size(tet_mesh.tet_vertices, boundary_faces(tet_mesh.tetrahedra),
                                                        max_edge)
    tri = surf_v[faces]
    cross = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    areas = 0.5 * np.linalg.norm(cross, axis=1)
    normals = cross / np.maximum(2 * areas, 1e-12)[:, None]
    centers = tri.mean(axis=1)
    # le maillage de frontiere des tetraedres n'a pas de sens garanti : une sonde juste au-dessus du centre
    # doit tomber hors de la piece
    inside = ~np.isnan(solid.phi_at(centers + 1e-3 * normals))
    normals[inside] *= -1
    return surf_v, faces, normals, areas, centers


def _stair_faces(tet_mesh: TetMesh, scalar_field: ScalarField, centers, normals, params: SkinZoneParams) -> np.ndarray:
    """Faces que les couches decoupent en escalier (voir `SkinZoneParams.stair_min_deg`) : la direction de croissance
    est le gradient de phi du tetraedre le plus proche du centre de la face."""
    if params.stair_min_deg is None or scalar_field.gradient is None:
        return np.ones(len(centers), bool)
    tet_centres = tet_mesh.tet_vertices[tet_mesh.tetrahedra].mean(axis=1)
    _d, tid = cKDTree(tet_centres).query(centers, workers=-1)
    g = scalar_field.gradient[tid]
    g = g / np.maximum(np.linalg.norm(g, axis=1), 1e-12)[:, None]
    angle = np.degrees(np.arccos(np.clip(np.einsum("ij,ij->i", normals, g), -1.0, 1.0)))
    return (angle >= params.stair_min_deg) & (angle <= params.stair_max_deg)


def _resolve(raw, axes, ref, machine: MachineProfile, step8: Step8Params):
    """Angles de tete et erreurs : axe impose par la position (machine R C Z B) ou axes tous libres (XYZAB, liste vide)."""
    if machine.position_coupled_axes:
        return _resolve_all_axis_angles_coupled(raw, axes, ref, machine, step8)
    return _resolve_all_axis_angles(raw, axes, ref, machine.platform_origin, step8)


def tool_directions(normals: np.ndarray, contact_deg: Optional[float]) -> np.ndarray:
    """Axe de la tete (pointe -> pivot) pour deposer une passe de lissage sur des faces de normales `normals` : la
    verticale tant que la face penche de moins de `contact_deg`, sinon la verticale penchee vers la normale de
    l'excedent seulement. Comme Element Aeolis, qui lisse les dessus buse verticale dans la limite de l'angle de la
    buse : une tete couchee sur la normale balayait la piece et le plateau (Benchy XYZAB : 640 mm2 de dessus du
    bastingage rejetes pour collision, 2026-12-01, limite #99). None : la normale (ancien comportement)."""
    n = np.asarray(normals, dtype=float)
    if contact_deg is None or not len(n):
        return n
    up = np.array([0.0, 0.0, 1.0])
    cos_t = np.clip(n @ up, -1.0, 1.0)
    theta = np.arccos(cos_t)
    side = n - cos_t[:, None] * up[None, :]
    s = np.linalg.norm(side, axis=1)
    side = np.where(s[:, None] > 1e-9, side / np.maximum(s, 1e-12)[:, None], 0.0)
    beta = np.clip(theta - np.radians(contact_deg), 0.0, None)
    return np.cos(beta)[:, None] * up[None, :] + np.sin(beta)[:, None] * side


def _head_angles(machine: MachineProfile, centers, normals, tri, contact_deg: Optional[float] = None):
    """Angles de tete (axe `tool_directions`, cinematique reelle) aux centres et ecart a cet axe en degres, pire du
    centre et des trois sommets (C impose par la position : l'orientation atteignable depend du point)."""
    normals = tool_directions(normals, contact_deg)
    axes = machine.rotation_axes
    step8 = Step8Params()
    ref = np.array([0.0, 0.0, 1.0])
    if len(centers) == 0:
        return np.zeros((0, len(axes))), np.zeros(0)
    raw = [_RawPoint(position=c, desired_direction=n, layer_id=0, segment_index=0, color_id=None,
                     feedrate=1.0, extrusion=0.0, is_travel=False) for c, n in zip(centers, normals)]
    a, err = _resolve(raw, axes, ref, machine, step8)
    corners = tri.reshape(-1, 3)
    raw_c = [_RawPoint(position=q, desired_direction=normals[j // 3], layer_id=0, segment_index=0,
                       color_id=None, feedrate=1.0, extrusion=0.0, is_travel=False) for j, q in enumerate(corners)]
    _a, err_c = _resolve(raw_c, axes, ref, machine, step8)
    dev = np.maximum(np.asarray(err), np.asarray(err_c).reshape(-1, 3).max(axis=1))
    return np.asarray(a), np.degrees(dev)


def _head_points(machine: MachineProfile, sim: CollisionSimParams, params: SkinZoneParams) -> np.ndarray:
    """Points de la tete (repere de la buse) hors de la zone de contact de la pointe, avec deux coques a la marge de
    securite."""
    head = _surface_sample_points(machine.nozzle_model, params.head_sample_spacing)
    head = _filter_nozzle_contact_zone(head, sim.nozzle_contact_clearance)
    # l'echantillonneur de l'etape 9 garde au moins un point par face du modele de tete (61 000 points sur la tete
    # v4) : un point par cellule de 0,6 x l'espacement suffit a ce pre-filtre, P5 controle ensuite tous les points
    _u, keep = np.unique(np.floor(head / (0.6 * params.head_sample_spacing)).astype(np.int64), axis=0,
                         return_index=True)
    head = head[np.sort(keep)]
    _c, _d, tid = trimesh.proximity.closest_point(machine.nozzle_model, head)
    hn = machine.nozzle_model.face_normals[tid]
    return np.vstack([head, head + sim.safety_margin * hn, head - sim.safety_margin * hn])


def compute(
    tet_mesh: TetMesh,
    scalar_field: ScalarField,
    isovalues: np.ndarray,
    machine: MachineProfile,
    sim: CollisionSimParams,
    params: Optional[SkinZoneParams] = None,
    sampling: Optional["ZoneSampling"] = None,
) -> SkinZones:
    """Statut de chaque face de la surface. `face_sample` : n'evaluer qu'un echantillon (graine fixe) de faces
    hors plateau ; les autres gardent `evaluated=False` et le statut 1 (jamais retenues)."""
    params = params or SkinZoneParams()
    sampling = sampling or ZoneSampling()
    face_sample, seed, surface, workers = sampling.face_sample, sampling.seed, sampling.surface, sampling.workers
    verts = tet_mesh.tet_vertices
    isovalues = np.sort(np.unique(np.asarray(isovalues, dtype=float)))
    solid = PrintedSolid(verts, tet_mesh.tetrahedra, scalar_field.values)
    surf_v, faces, normals, areas, centers = surface_mesh(tet_mesh, solid, params.max_edge, surface)

    solid.tolerance = -1e-6                  # sommets de surface : sur la frontiere
    surf_phi = solid.phi_at(surf_v)
    solid.tolerance = -1e-9
    lost = np.isnan(surf_phi)
    if lost.any():
        surf_phi[lost] = scalar_field.values[cKDTree(verts).query(surf_v[lost])[1]]
    tri = surf_v[faces]
    status = np.full(len(faces), STATUS_UNREACHABLE, dtype=np.int8)
    free = tri[:, :, 2].max(axis=1) >= verts[:, 2].min() + PLATE_CONTACT_TOL
    status[~free] = STATUS_PLATE_CONTACT
    moment = np.clip(np.searchsorted(isovalues, surf_phi[faces].max(axis=1) - 1e-9, side="left"), 0,
                     len(isovalues) - 1)

    candidates = np.flatnonzero(free)
    stairs = _stair_faces(tet_mesh, scalar_field, centers, normals, params)
    if sampling.clear_of is not None and len(sampling.clear_of[0]):
        dist, _i = cKDTree(sampling.clear_of[0]).query(centers, distance_upper_bound=sampling.clear_of[1], workers=-1)
        stairs &= ~np.isfinite(dist)
    if sampling.only_near is not None:
        near = np.zeros(len(centers), dtype=bool)
        if len(sampling.only_near[0]):
            dist, _i = cKDTree(sampling.only_near[0]).query(centers, distance_upper_bound=sampling.only_near[1],
                                                           workers=-1)
            near = np.isfinite(dist)
        stairs &= near
    status[free & ~stairs] = STATUS_NO_STEPS
    candidates = candidates[stairs[candidates]]
    if face_sample is not None and face_sample < len(candidates):
        candidates = np.sort(np.random.default_rng(seed).choice(candidates, size=face_sample, replace=False))
    evaluated = np.zeros(len(faces), bool)
    evaluated[candidates] = True
    status[candidates] = STATUS_RETAINED
    rep, group = access.representatives(centers, normals, candidates, params.group_cell)

    angles = np.zeros((len(faces), len(machine.rotation_axes)))
    deviation = np.zeros(len(faces))
    rep_angles, rep_dev = _head_angles(machine, centers[rep], normals[rep], tri[rep], params.contact_deg)
    angles[candidates] = rep_angles[group]
    spread = np.degrees(np.arccos(np.clip(np.einsum("ij,ij->i", normals[candidates], normals[rep][group]), -1, 1)))
    deviation[candidates] = rep_dev[group] + spread
    status[candidates[deviation[candidates] > params.head_tolerance_deg]] = STATUS_UNREACHABLE

    head = _head_points(machine, sim, params)
    reach_rep = np.flatnonzero(rep_dev <= params.head_tolerance_deg)
    grid = access.PhiGrid.build(verts, tet_mesh.tetrahedra, scalar_field.values, params.access_cell)
    plate_r, last_r = access.last_accessible(grid, head, rotation_matrices(rep_angles[reach_rep], machine.rotation_axes),
                                             centers[rep[reach_rep]], isovalues, sim.safety_margin)
    plate_g = np.zeros(len(rep), bool)
    last_g = np.full(len(rep), -1)
    plate_g[reach_rep], last_g[reach_rep] = plate_r, last_r
    last_all = np.full(len(faces), -1)
    last_all[candidates] = last_g[group]
    on_plate = np.zeros(len(faces), bool)
    on_plate[candidates] = plate_g[group]
    status[(status == STATUS_RETAINED) & on_plate] = STATUS_PLATE
    blocked = np.zeros(len(faces), bool)
    blocked[candidates] = last_all[candidates] < moment[candidates]
    status[(status == STATUS_RETAINED) & blocked] = STATUS_OBJECT
    return SkinZones(vertices=surf_v, faces=faces, normals=normals, areas=areas, status=status, moment=moment,
                     deviation_deg=deviation, evaluated=evaluated, angles=angles, last_access=last_all,
                     phi=surf_phi, isovalues=isovalues)


# --- partition en morceaux, bandes de moments et zones (fin de P2 de la voie Bird, inchangee) -------------------
from scipy.sparse import coo_matrix  # noqa: E402
from scipy.sparse.csgraph import connected_components  # noqa: E402
from element_ardor.skin import surface_paths as sp  # noqa: E402

EDGE_FACE_ANGLE_DEG = 150.0               # arete vive : angle ENTRE LES FACES en dessous
MIN_ZONE_AREA = 4.0 * NOZZLE_WIDTH ** 2   # plus petit : pas de couche de surface
MICRO_INRADIUS = 1.5 * NOZZLE_WIDTH       # micro-zone : plus grande distance au bord en dessous
STATUS_SMALL, STATUS_MICRO = 5, 6
STATUS_NAMES[5] = "zone trop petite"
STATUS_NAMES[6] = "micro-zone non lissee"


def layer_rank(values, isovalues):
    """Rang de la couche qui porte la hauteur deformee `values`."""
    return np.clip(np.searchsorted(isovalues, values - 1e-9, side="left"), 0, len(isovalues) - 1)


def face_adjacency(faces):
    edges = np.sort(np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]]), axis=1)
    owner = np.tile(np.arange(len(faces)), 3)
    order = np.lexsort((edges[:, 1], edges[:, 0]))
    e, o = edges[order], owner[order]
    same = np.all(e[1:] == e[:-1], axis=1)
    a, b = o[:-1][same], o[1:][same]
    n = len(faces)
    return coo_matrix((np.ones(len(a) * 2), (np.r_[a, b], np.r_[b, a])), shape=(n, n)).tocsr()


def minimal_stabbing(lo, hi):
    """Plus petit ensemble de moments touchant tous les intervalles [lo, hi]
    (glouton exact : extremite droite croissante)."""
    points = []
    for i in np.argsort(hi, kind="stable"):
        if not points or points[-1] < lo[i]:
            points.append(int(hi[i]))
    return np.array(points)


def split_along_level(vertices, faces, phi, face_mask, level):
    """Coupe les faces de `face_mask` traversees par phi = level (phi lineaire
    sur chaque face : coupe exacte). Sommets crees partages entre faces
    voisines (cle = arete). Rend (vertices, faces, phi, parent) ; parent =
    index de la face coupee d'origine pour chaque nouvelle face."""
    s = phi[faces] - level
    pos = s >= 0
    cross = face_mask & (pos.any(axis=1) & ~pos.all(axis=1))
    parent = np.arange(len(faces))
    if not cross.any():
        return vertices, faces, phi, parent
    ci = np.flatnonzero(cross)
    f, sp = faces[ci], pos[ci]
    # sommet isole en premier (celui dont le signe differe des deux autres), orientation conservee
    alone = np.where(sp.sum(axis=1) == 1, np.argmax(sp, axis=1), np.argmin(sp, axis=1))
    roll = np.stack([alone, (alone + 1) % 3, (alone + 2) % 3], axis=1)
    f = np.take_along_axis(f, roll, axis=1)
    a, b, c = f[:, 0], f[:, 1], f[:, 2]
    new_v, new_phi, key_index = [], [], {}

    def edge_point(p, q):
        out = np.empty(len(p), int)
        for j, (u, w) in enumerate(zip(p, q)):
            key = (min(u, w), max(u, w))
            if key not in key_index:
                su, sw = phi[u] - level, phi[w] - level
                t = su / (su - sw)
                if t <= 1e-9:
                    key_index[key] = u
                elif t >= 1 - 1e-9:
                    key_index[key] = w
                else:
                    key_index[key] = len(vertices) + len(new_v)
                    new_v.append(vertices[u] + t * (vertices[w] - vertices[u]))
                    new_phi.append(level)
            out[j] = key_index[key]
        return out

    pab, pac = edge_point(a, b), edge_point(a, c)
    tri = np.concatenate([np.stack([a, pab, pac], 1), np.stack([pab, b, c], 1), np.stack([pab, c, pac], 1)])
    par = np.tile(ci, 3)
    good = (tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])
    keep = np.flatnonzero(~cross)
    vertices = np.vstack([vertices, np.array(new_v).reshape(-1, 3)])
    phi = np.concatenate([phi, np.array(new_phi)])
    return vertices, np.vstack([faces[keep], tri[good]]), phi, np.concatenate([keep, par[good]])




class _FacesWithin:
    """Faces dont un sommet ou le centre est a `radius` (inclus) d'un point donne. Les arbres portent la SURFACE
    (sommets, centres des faces), construits une fois par partition ; chaque lot de points (rognage, chaque contact
    re-cale) n'interroge que son voisinage, au lieu d'un arbre par lot interroge par les 1,2 million de sommets de
    faces (2,5 des 12 s d'une partition de la peau complete du Benchy)."""

    def __init__(self, vertices: np.ndarray, faces: np.ndarray, centers: np.ndarray, radius: float):
        self.faces, self.radius = faces, float(radius)
        self.vertex_tree, self.centre_tree = cKDTree(vertices), cKDTree(centers)

    def __call__(self, points: np.ndarray) -> np.ndarray:
        near_v = np.zeros(self.vertex_tree.n, bool)
        near_v[_flat(self.vertex_tree.query_ball_point(points, self.radius))] = True
        out = near_v[self.faces].any(axis=1)
        out[_flat(self.centre_tree.query_ball_point(points, self.radius))] = True
        return out


def _flat(lists) -> np.ndarray:
    return np.fromiter((i for sub in lists for i in sub), dtype=np.intp)


@dataclass(frozen=True)
class PartitionShape:
    """Decoupage de `partition` : arete vive (angle entre les faces en dessous), lissage des facettes, rayon des
    micro-zones, aire des ilots de bande rattaches."""
    edge_face_angle: float = EDGE_FACE_ANGLE_DEG
    facet_smoothing: Optional[float] = None
    micro_inradius: float = MICRO_INRADIUS
    island_area: float = 0.0     # mm2 : ilots de bande rattaches a la voisine (`_absorb_islands`) ; 0 = aucun


def partition(z: SkinZones, shape: PartitionShape = PartitionShape(), trim_points=None, trim_radius: float = 2.0,
              retime=None, latest_band: bool = False, radius_cache=None) -> dict:
    """Morceaux (aretes vives), bandes de moments en nombre minimal, frontieres lisses le long des isovaleurs, zones,
    micro-zones : renvoie le dictionnaire que la voie Bird ecrivait dans `_skin_pass<k>.npz` (cles `vertices`,
    `faces`, `status`, `moment`, `zone`, `zone_moment`, `normals`, `areas`, `isovalues`, `nozzle_width`, ...).
    `trim_points` : points de collision cumules de P5 (rognage local), faces a moins de `trim_radius` retirees.
    `retime` : liste de (points, moment) -- la tete a touche la PIECE en lissant ces points au moment donne : les
    faces a moins de `trim_radius` ne sont plus accessibles a ce moment (dernier moment accessible ramene a mi-chemin
    entre leur propre moment et celui-ci) ; la partition les remet dans une bande plus precoce, ou les retire si plus aucune ne convient.
    `radius_cache` : dictionnaire garde par l'appelant entre deux partitions (`surface_paths.merge_micro_zones`)."""
    isovalues = z.isovalues
    surf_vertices, faces, surf_phi = z.vertices, z.faces, z.phi
    normals, angles, status, moment, last = z.normals, z.angles, z.status.copy(), z.moment, z.last_access.copy()
    n_faces = len(faces)
    tri = surf_vertices[faces]
    # faces non evaluees (echantillon) : jamais retenues
    status[~z.evaluated & (status == STATUS_RETAINED)] = STATUS_UNREACHABLE
    areas = z.areas
    centers = tri.mean(axis=1)
    within = _FacesWithin(surf_vertices, faces, centers, trim_radius)
    if trim_points is not None:
        trim_pts = np.asarray(trim_points, dtype=float).reshape(-1, 3)
        if len(trim_pts):
            status[(status == 0) & within(trim_pts)] = STATUS_OBJECT
    last_p2 = last.copy()
    for pts, at in (retime or ()):
        pts = np.asarray(pts, dtype=float).reshape(-1, 3)
        if len(pts):
            sel = within(pts)
            # a mi-chemin entre le moment propre de la face (le plus tot possible : la matiere voisine n'est montee
            # qu'a sa hauteur) et le moment fautif : l'ecart est divise par deux a chaque tour de la boucle de P5
            last[sel] = np.minimum(last[sel], np.minimum((moment[sel] + int(at)) // 2, int(at) - 1))
    status[(status == 0) & (last < moment)] = STATUS_OBJECT
    pinned = last < last_p2               # faces re-calees par P5 : jamais rattachees a une bande plus tardive
    return _partition_core(
        _PartitionInput(surf_vertices, faces, surf_phi, normals, angles, status, moment, last, areas, isovalues,
                        latest_band, shape.island_area, pinned),
        shape.edge_face_angle, shape.facet_smoothing, shape.micro_inradius, radius_cache)


def _assign_bands(piece2, band_moments: dict, moment2, last2, n_edge_pieces: int, n_faces: int, latest=False):
    """Bande de chaque face : plus petit moment choisi >= moment porteur ET <= dernier moment accessible ; avec
    `latest`, le plus GRAND (seules les faces que la tete ne peut plus atteindre plus tard partent dans une bande
    precoce : la frontiere entre bandes reste autour de l'obstacle au lieu de traverser tout le morceau)."""
    band = np.full(n_faces, -1)
    for p in range(n_edge_pieces):
        sel = np.flatnonzero(piece2 == p)
        pts = band_moments[p]
        if latest:
            j = np.searchsorted(pts, last2[sel], side="right") - 1
            ok = j >= 0
            ok[ok] = pts[j[ok]] >= moment2[sel][ok]
        else:
            j = np.searchsorted(pts, moment2[sel], side="left")
            ok = j < len(pts)
            ok[ok] = pts[j[ok]] <= last2[sel][ok]
        # repli (rare) : premier moment choisi valide pour la face
        for q in np.flatnonzero(~ok):
            valid = np.flatnonzero((pts >= moment2[sel[q]]) & (pts <= last2[sel[q]]))
            j[q] = valid[0] if len(valid) else -1
        band[sel] = np.where(j >= 0, j, -1)
    return band


ISLAND_AREA = 15.0     # mm2 : ilot de bande rattache a sa voisine (`_absorb_islands`, limite #100)


def _absorb_islands(f, areas2, movable, piece2, band, moment2, band_moments: dict, max_area=ISLAND_AREA):
    """Rattache a la bande voisine (meme morceau, plus longue frontiere commune) chaque ilot de bande de moins de
    `max_area` mm2, si cette bande vient apres le moment porteur de toutes ses faces (la matiere dessous est la).
    Le dernier moment accessible de P2 est estime avec une tete echantillonnee tous les 5 mm : il est bruite, et la
    bande la plus tardive (`latest_band`) semait le toit du Benchy d'ilots de quelques mm2, devenus autant de petites
    zones aux motifs differents. Le rattachement peut depasser cette estimation : P5 controle ensuite chaque point
    avec la tete complete, et la boucle de rognage re-cale ce qui touche ; ses faces re-calees ne sont pas
    `movable` (ni deplacees, ni comptees comme voisines), sinon le rattachement defait le re-calage a chaque tour."""
    kept = np.flatnonzero(movable & (band >= 0))
    if not len(kept):
        return band
    adj = face_adjacency(f[kept]).tocoo()
    piece_k, moment_k, band_k = piece2[kept], moment2[kept], band[kept]
    for _round in range(3):
        same = (piece_k[adj.row] == piece_k[adj.col]) & (band_k[adj.row] == band_k[adj.col])
        g = coo_matrix((np.ones(same.sum()), (adj.row[same], adj.col[same])), shape=(len(kept),) * 2)
        n, comp = connected_components(g, directed=False)
        comp_area = np.bincount(comp, weights=areas2[kept], minlength=n)
        members, border = _group_by(comp, n), _border_by_component(comp, adj, n)
        changed = False
        for c in np.flatnonzero(comp_area < max_area):
            ids = members[c]
            other = border[c]
            other = other[piece_k[other] == piece_k[ids[0]]]
            if not len(other):
                continue
            p = int(piece_k[ids[0]])
            need = int(moment_k[ids].max())
            bands, counts = np.unique(band_k[other], return_counts=True)
            for b in bands[np.argsort(-counts)]:
                if band_moments[p][b] >= need:
                    band_k[ids] = b
                    changed = True
                    break
        band[kept] = band_k
        if not changed:
            break
    return band


def _group_by(label, n: int) -> list:
    """Indices de chaque etiquette 0..n-1, croissants (un tri stable au lieu d'un `label == c` par etiquette)."""
    order = np.argsort(label, kind="stable")
    return np.split(order, np.cumsum(np.bincount(label, minlength=n))[:-1])


def _border_by_component(comp, adj, n: int) -> list:
    """Pour chaque composante, faces voisines hors de la composante (`adj.col` des aretes qui en sortent), dans
    l'ordre des aretes."""
    out = comp[adj.row] != comp[adj.col]
    rows, cols = adj.row[out], adj.col[out]
    order = np.argsort(comp[rows], kind="stable")
    return np.split(cols[order], np.cumsum(np.bincount(comp[rows], minlength=n))[:-1])


def _connected_zones(f, areas2, status2, piece2, band, moment2):
    """Zones = composantes connexes de (morceau, bande) ; les zones sous MIN_ZONE_AREA passent au statut 5.
    Retourne `(zone par face, zone_moment)`."""
    zone = np.full(len(f), -1)
    zone_moment = []
    kept2 = np.flatnonzero((status2 == 0) & (band >= 0))
    adj2 = face_adjacency(f[kept2]).tocoo()
    same = (piece2[kept2][adj2.row] == piece2[kept2][adj2.col]) & (band[kept2][adj2.row] == band[kept2][adj2.col])
    g2 = coo_matrix((np.ones(same.sum()), (adj2.row[same], adj2.col[same])), shape=(len(kept2),) * 2)
    _n, comp = connected_components(g2, directed=False)
    for c in range(comp.max() + 1 if len(kept2) else 0):
        ids = kept2[comp == c]
        if areas2[ids].sum() < MIN_ZONE_AREA:
            status2[ids] = 5
            continue
        zone[ids] = len(zone_moment)
        zone_moment.append(int(moment2[ids].max()))          # au plus tot
    return zone, np.array(zone_moment, dtype=int)


@dataclass(frozen=True)
class _PartitionInput:
    """Surface analysee et statuts par face (entree de `_partition_core`)."""
    surf_vertices: np.ndarray
    faces: np.ndarray
    surf_phi: np.ndarray
    normals: np.ndarray
    angles: np.ndarray
    status: np.ndarray
    moment: np.ndarray
    last: np.ndarray
    areas: np.ndarray
    isovalues: np.ndarray
    latest_band: bool = False
    island_area: float = 0.0
    pinned: Optional[np.ndarray] = None


def _partition_core(inp: _PartitionInput, edge_face_angle, facet_smoothing, micro_inradius, radius_cache=None) -> dict:
    surf_vertices, faces, surf_phi, normals, angles = inp.surf_vertices, inp.faces, inp.surf_phi, inp.normals, inp.angles
    status, moment, last, areas, isovalues = inp.status, inp.moment, inp.last, inp.areas, inp.isovalues
    n_faces = len(faces)
    kept = np.flatnonzero(status == 0)
    adj = face_adjacency(faces[kept]).tocoo()
    cos_n = np.einsum("ij,ij->i", normals[kept][adj.row], normals[kept][adj.col])
    deviation = np.degrees(np.arccos(np.clip(cos_n, -1, 1)))      # angle entre normales
    cut_above = 180.0 - edge_face_angle
    if facet_smoothing is not None:
        cut_above = max(cut_above, facet_smoothing)
    link = deviation <= cut_above
    graph = coo_matrix((np.ones(link.sum()), (adj.row[link], adj.col[link])), shape=(len(kept),) * 2)
    _n, piece_of_kept = connected_components(graph, directed=False)
    piece = np.full(n_faces, -1)
    piece[kept] = piece_of_kept
    n_edge_pieces = piece_of_kept.max() + 1 if len(kept) else 0

    band_moments = {}                       # morceau -> moments choisis (croissants)
    levels_needed = {}                      # isovaleur -> faces (d'origine) a couper
    for p in range(n_edge_pieces):
        ids = np.flatnonzero(piece == p)
        points = minimal_stabbing(moment[ids], last[ids])
        band_moments[p] = points
        for m in points[:-1]:
            levels_needed.setdefault(float(isovalues[m]), []).append(ids)

    # coupe exacte le long des lignes de niveau (frontieres lisses)
    v, f, phi = surf_vertices, faces, surf_phi.copy()
    origin = np.arange(n_faces)             # face d'origine de chaque face courante
    for level in sorted(levels_needed):
        mask_orig = np.zeros(n_faces, bool)
        mask_orig[np.concatenate(levels_needed[level])] = True
        v, f, phi, par = split_along_level(v, f, phi, mask_orig[origin], level)
        origin = origin[par]

    # attributs herites de la face d'origine ; moment porteur recalcule
    status2, piece2, last2 = status[origin], piece[origin], last[origin]
    moment2 = layer_rank(phi[f].max(axis=1), isovalues)
    band = _assign_bands(piece2, band_moments, moment2, last2, n_edge_pieces, len(f), inp.latest_band)
    tri2 = v[f]
    areas2 = 0.5 * np.linalg.norm(np.cross(tri2[:, 1] - tri2[:, 0], tri2[:, 2] - tri2[:, 0]), axis=1)
    if inp.island_area > 0:
        pinned2 = np.zeros(len(f), bool) if inp.pinned is None else inp.pinned[origin]
        band = _absorb_islands(f, areas2, (status2 == 0) & ~pinned2, piece2, band, moment2, band_moments,
                               inp.island_area)
    zone, zone_moment = _connected_zones(f, areas2, status2, piece2, band, moment2)
    # micro-zones : rattachees a une voisine si la fusion reste accessible,
    # sinon NON lissees (decision utilisateur du 2026-09-28) -- statut 6, hors zone,
    # donc ni creusees par P3 ni tracees par P4
    zone, merged_moment, zone_merges, micro_left = sp.merge_micro_zones(
        v, f, areas2, zone, zone_moment, last2, micro_inradius, radius_cache)
    for z in micro_left:
        status2[zone == z] = 6
        zone[zone == z] = -1
    live = sorted(set(zone[zone >= 0].tolist()))
    remap = np.full(len(zone_moment), -1)
    remap[live] = np.arange(len(live))
    zone = np.where(zone >= 0, remap[np.maximum(zone, 0)], -1)
    zone_moment = np.array([merged_moment[z] for z in live], dtype=int)
    zone_merges = np.array([(remap[q] if remap[q] >= 0 else -1, zz, m) for zz, q, _a, _b, m, _l in zone_merges],
                           dtype=int).reshape(-1, 3)
    normals2, angles2 = normals[origin], angles[origin]
    return dict(vertices=v, faces=f, status=status2, moment=moment2, zone=zone,
                zone_moment=zone_moment, angles=angles2, normals=normals2, areas=areas2, isovalues=isovalues,
                nozzle_width=NOZZLE_WIDTH, last_access=last2, origin=origin, edge_piece=piece2,
                surface_vertices=surf_vertices, surface_faces=faces, surface_status=status,
                edge_face_angle=edge_face_angle, zone_merges=zone_merges, micro_inradius=micro_inradius)
