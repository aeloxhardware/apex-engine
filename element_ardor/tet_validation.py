"""Validation d'un maillage de tétraèdres avant le solveur du champ : distingue les cas, chacun avec son code.

Un tétraèdre « de volume 0 » et un tétraèdre « de volume NaN » ne sont pas le même défaut : le premier est un élément
aplati, souvent tolérable en petit nombre ; le second vient de coordonnées corrompues et contamine tout le système
linéaire. Le code de `step4_field_solver` traitait les deux pareil (`abs(NaN) > 1e-14` est faux : le NaN était rangé
comme « dégénéré » et mis à zéro, sans signal).

Chaque tétraèdre est classé dans UNE catégorie, par priorité décroissante :

| ordre | code        | cas                                                           | traitement           |
|-------|-------------|---------------------------------------------------------------|----------------------|
| 1     | TET.Q.3.1   | indice de sommet hors bornes                                  | fatal                |
| 2     | TET.S.2.1   | une coordonnée de sommet est NaN ou infinie                   | fatal                |
| 3     | TET.Q.1.5   | volume non fini, ou coordonnée de plus de 1 km (aberrante)    | fatal                |
| 4     | TET.Q.3.2   | un même indice de sommet répété dans le tétraèdre             | compté, signalé      |
| 5     | TET.Q.1.6   | deux sommets distincts de mêmes coordonnées                   | compté, signalé      |
| 6     | TET.Q.1.1   | volume nul : sommets distincts, coplanaires ou alignés        | compté, signalé      |

Puis, sur les tétraèdres restants, deux détecteurs d'AUTO-INTERSECTION (champ scalaire multivalué : deux valeurs de φ
au même point), tous deux fatals, sans seuil : `TET.Q.4.1`/`TET.Q.4.2` (repli, voir `find_folds`) et `TET.Q.1.3`
(recouvrement, voir `find_overlaps`). Principe retenu : ce qui peut arriver mathématiquement et physiquement est
supposé arriver ; ces tests n'ont pas de faux positif géométrique (0 sur les quatre modèles de référence).

Les cas fatals ne peuvent pas être légitimes. Les cas comptés ne l'arrêtent pas : leur seuil de tolérance n'a pas été
mesuré sur les modèles de référence, donc aucun seuil n'est activé (`FieldSolverError` serait un mécanisme non mesuré).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np

from core import progress as _progress
from core.errors import ApexError

ZERO_VOLUME_EPS = 1e-14      # mm3, le seuil déjà employé par `step4_field_solver._compute_shape_gradients`
MAX_COORDINATE = 1e6         # mm : au-delà (1 km), la coordonnée est aberrante pour une imprimante de bureau

OUT_OF_RANGE = "TET.Q.3.1"
NON_FINITE_COORD = "TET.S.2.1"
ABSURD_VOLUME = "TET.Q.1.5"
REPEATED_INDEX = "TET.Q.3.2"
COINCIDENT_VERTICES = "TET.Q.1.6"
ZERO_VOLUME = "TET.Q.1.1"
OVERLAP = "TET.Q.1.3"            # un centre de tétraèdre à l'intérieur d'un autre
FOLD_SAME_SIDE = "TET.Q.4.1"     # deux tétraèdres du même côté de leur face commune
FOLD_OVER_SHARED = "TET.Q.4.2"   # face partagée par plus de deux tétraèdres

FATAL = (OUT_OF_RANGE, NON_FINITE_COORD, ABSURD_VOLUME)       # ordre de priorité
COUNTED = (REPEATED_INDEX, COINCIDENT_VERTICES, ZERO_VOLUME)
ORDER = (*FATAL, *COUNTED)                                # ordre de classement des catégories
LABELS = {
    OUT_OF_RANGE: "indice de sommet hors bornes",
    NON_FINITE_COORD: "coordonnée de sommet non finie (NaN ou infinie)",
    ABSURD_VOLUME: "volume non fini ou coordonnée aberrante (> 1 km)",
    REPEATED_INDEX: "indice de sommet répété",
    COINCIDENT_VERTICES: "deux sommets de mêmes coordonnées",
    ZERO_VOLUME: "volume nul (sommets coplanaires ou alignés)",
}


@dataclass(frozen=True)
class TetDiagnosis:
    """Nombre de tétraèdres par catégorie et indice du premier de chaque catégorie."""

    total: int
    counts: dict[str, int] = field(default_factory=dict)
    first: dict[str, int] = field(default_factory=dict)

    @property
    def fatal_code(self) -> str | None:
        return next((c for c in FATAL if self.counts.get(c)), None)

    @property
    def degenerate(self) -> int:
        return sum(self.counts.get(c, 0) for c in COUNTED)

    def summary(self) -> str:
        parts = [f"{self.counts[c]} {LABELS[c]} [{c}]" for c in ORDER if self.counts.get(c)]
        return f"{', '.join(parts)} sur {self.total} tetraedres"


def _volumes(corners: np.ndarray) -> np.ndarray:
    """Volume signé de chaque tétraèdre : `corners` (T,4,3)."""
    e1, e2, e3 = (corners[:, i] - corners[:, 0] for i in (1, 2, 3))
    with np.errstate(all="ignore"):               # un débordement est un résultat, pas une alerte
        return np.einsum("ij,ij->i", e1, np.cross(e2, e3)) / 6.0


def _coincident(corners: np.ndarray) -> np.ndarray:
    same = np.zeros(len(corners), dtype=bool)
    for i in range(4):
        for j in range(i + 1, 4):
            same |= np.all(corners[:, i] == corners[:, j], axis=1)
    return same


def _repeated(tets: np.ndarray) -> np.ndarray:
    srt = np.sort(tets, axis=1)
    return np.any(srt[:, 1:] == srt[:, :-1], axis=1)


def diagnose_tetrahedra(vertices: np.ndarray, tetrahedra: np.ndarray,
                        zero_volume_eps: float = ZERO_VOLUME_EPS) -> TetDiagnosis:
    """Classe chaque tétraèdre dans une catégorie (voir le tableau du module). Vectorisé, sans copie du maillage."""
    vertices = np.asarray(vertices)
    tets = np.asarray(tetrahedra)
    total = len(tets)
    if total == 0:
        return TetDiagnosis(0)
    pending = np.ones(total, dtype=bool)               # tétraèdres pas encore classés
    category = np.zeros(total, dtype=np.int8)           # 0 = pas de défaut, sinon rang dans `ORDER` + 1

    def take(mask: np.ndarray, code: str) -> None:
        hit = mask & pending
        category[hit] = ORDER.index(code) + 1
        pending[hit] = False

    take(np.any((tets < 0) | (tets >= len(vertices)), axis=1), OUT_OF_RANGE)
    sane = np.flatnonzero(pending)
    corners = vertices[tets[sane]].astype(np.float64, copy=False)
    take(_scatter(total, sane, ~np.isfinite(corners).all(axis=(1, 2))), NON_FINITE_COORD)
    sane = np.flatnonzero(pending)
    corners = vertices[tets[sane]].astype(np.float64, copy=False)
    volume = _volumes(corners)
    huge = (np.abs(corners) > MAX_COORDINATE).any(axis=(1, 2))
    take(_scatter(total, sane, ~np.isfinite(volume) | huge), ABSURD_VOLUME)
    take(_repeated(tets), REPEATED_INDEX)
    sane = np.flatnonzero(pending)
    corners = vertices[tets[sane]].astype(np.float64, copy=False)
    take(_scatter(total, sane, _coincident(corners)), COINCIDENT_VERTICES)
    volume = _volumes(corners)
    take(_scatter(total, sane, np.abs(volume) <= zero_volume_eps), ZERO_VOLUME)
    counts, first = {}, {}
    for rank, code in enumerate(ORDER, 1):
        idx = np.flatnonzero(category == rank)
        if len(idx):
            counts[code], first[code] = int(len(idx)), int(idx[0])
    return TetDiagnosis(total, counts, first)


def _scatter(total: int, positions: np.ndarray, flags: np.ndarray) -> np.ndarray:
    """Replace un masque calculé sur un sous-ensemble (`positions`) dans l'espace de tous les tétraèdres."""
    out = np.zeros(total, dtype=bool)
    out[positions] = flags
    return out


# ---------------------------------------------------------------------------------------------------------------
# Auto-intersection : des tétraèdres qui se recouvrent portent deux valeurs de φ au même point (champ replié).
# ---------------------------------------------------------------------------------------------------------------

def _tet_faces(tets: np.ndarray) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Les 4 faces de chaque tétraèdre : (sommets de la face (4T,3), sommet opposé (4T,), tétraèdre (4T,))."""
    count = len(tets)
    opposite_slot = np.tile(np.arange(4), count)
    tet_id = np.repeat(np.arange(count), 4)
    others = np.array([[1, 2, 3], [0, 2, 3], [0, 1, 3], [0, 1, 2]])           # face opposée au sommet i
    face = np.take_along_axis(tets[tet_id], others[opposite_slot], axis=1)
    return face, tets[tet_id, opposite_slot], tet_id


@dataclass(frozen=True)
class FoldDiagnosis:
    """Faces intérieures où le maillage se replie sur lui-même."""

    interior_faces: int = 0
    same_side: int = 0           # deux tétraèdres du même côté de leur face commune : repli
    over_shared: int = 0         # faces partagées par plus de 2 tétraèdres : recouvrement
    first_tets: tuple[int, int] | None = None

    @property
    def folded(self) -> int:
        return self.same_side + self.over_shared


def find_folds(vertices: np.ndarray, tetrahedra: np.ndarray) -> FoldDiagnosis:
    """Teste chaque face partagée : les deux sommets opposés doivent être de PART ET D'AUTRE de la face.

    Dans un maillage conforme (sans recouvrement), c'est toujours vrai. Un repli, ou une seconde nappe qui
    traverse la première, donne des paires du même côté ou des faces à plus de 2 tétraèdres. Sans cause externe :
    la seule donnée est la géométrie, donc le test vaut quelle que soit l'orientation des tétraèdres."""
    tets = np.asarray(tetrahedra)
    if len(tets) < 2:
        return FoldDiagnosis()
    face, opposite, tet_id = _tet_faces(tets)
    key = np.sort(face, axis=1)
    order = np.lexsort((key[:, 2], key[:, 1], key[:, 0]))
    key, face, opposite, tet_id = key[order], face[order], opposite[order], tet_id[order]
    same = np.all(key[1:] == key[:-1], axis=1)                                 # ligne i et i+1 : même face
    run_start = np.concatenate([[True], ~same])
    run_id = np.cumsum(run_start) - 1
    run_len = np.bincount(run_id)
    pair_rows = np.flatnonzero(run_start)[run_len == 2]                         # faces partagées par exactement 2
    over_shared = int((run_len > 2).sum())
    if len(pair_rows) == 0:
        return FoldDiagnosis(0, 0, over_shared)
    a, b, c = (vertices[face[pair_rows, i]].astype(np.float64) for i in range(3))
    side = [np.einsum("ij,ij->i", np.cross(b - a, c - a), vertices[opposite[pair_rows + k]] - a) for k in (0, 1)]
    scale = float(np.ptp(vertices, axis=0).max()) ** 3
    solid = (np.abs(side[0]) > 1e-12 * scale) & (np.abs(side[1]) > 1e-12 * scale)   # ignore les pièces plates
    bad = solid & (side[0] * side[1] > 0)
    first = None
    if bad.any():
        row = pair_rows[np.flatnonzero(bad)[0]]
        first = (int(tet_id[row]), int(tet_id[row + 1]))
    return FoldDiagnosis(len(pair_rows), int(bad.sum()), over_shared, first)


def volume_budget(vertices: np.ndarray, tetrahedra: np.ndarray, surface_vertices: np.ndarray,
                  surface_faces: np.ndarray) -> tuple[float, float]:
    """(somme des volumes des tétraèdres, volume de la surface fermée) : égaux si les tétraèdres remplissent
    l'intérieur sans trou ni recouvrement. Un recouvrement fait dépasser la somme."""
    corners = np.asarray(vertices)[np.asarray(tetrahedra)].astype(np.float64)
    tet_total = float(np.abs(_volumes(corners)).sum())
    s = np.asarray(surface_vertices, dtype=np.float64)[np.asarray(surface_faces)]
    surface = abs(float(np.einsum("ij,ij->i", s[:, 0], np.cross(s[:, 1], s[:, 2])).sum()) / 6.0)
    return tet_total, surface


@dataclass(frozen=True)
class OverlapDiagnosis:
    """Tétraèdres dont le centre tombe strictement à l'intérieur d'un AUTRE tétraèdre (recouvrement certain)."""

    overlapping: int = 0
    first_pair: tuple[int, int] | None = None     # (tétraèdre dont le centre est dedans, tétraèdre qui le contient)


def _inverse_edges(corners: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Inverse de la matrice des arêtes de chaque tétraèdre ; `ok` écarte les tétraèdres plats (non inversibles)."""
    edges = np.transpose(corners[:, 1:, :] - corners[:, 0:1, :], (0, 2, 1))
    det = np.linalg.det(edges)
    ok = np.abs(det) > 1e-12 * max(float(np.ptp(corners)) ** 3, 1e-300)
    inverse = np.zeros_like(edges)
    inverse[ok] = np.linalg.inv(edges[ok])
    return inverse, ok


def find_overlaps(vertices: np.ndarray, tetrahedra: np.ndarray, margin: float = 1e-6,
                  chunk: int = 200_000) -> OverlapDiagnosis:
    """Cherche un tétraèdre dont le centre est STRICTEMENT dans un autre (coordonnées barycentriques > `margin`).

    Un maillage sain n'a jamais deux tétraèdres d'intérieurs communs : le test n'a pas de faux positif géométrique.
    Il attrape ce que le test par faces ne voit pas : une seconde nappe qui n'est reliée à la première par aucune
    face (deux corps qui se chevauchent, copie décalée). Limite connue : deux tétraèdres qui se traversent sans
    qu'aucun centre ne tombe dans l'autre ne sont pas vus ; le test par faces et le bilan de volume les couvrent
    souvent, mais pas toujours."""
    from scipy.spatial import cKDTree
    tets = np.asarray(tetrahedra)
    if len(tets) < 2:
        return OverlapDiagnosis()
    corners = np.asarray(vertices)[tets].astype(np.float64)
    centers = corners.mean(axis=1)
    radius = np.linalg.norm(corners - centers[:, None, :], axis=2).max(axis=1) * (1 + 1e-9)
    inverse, ok = _inverse_edges(corners)
    tree = cKDTree(centers)
    total, first = 0, None
    for start in range(0, len(tets), chunk):
        _progress.report(start, len(tets), span=(0.45, 1.0))   # R-017 : tetraedres deja testes
        stop = min(start + chunk, len(tets))
        hits = tree.query_ball_point(centers[start:stop], r=radius[start:stop], return_sorted=False)
        container = np.repeat(np.arange(start, stop), [len(h) for h in hits])
        inside = np.fromiter((i for h in hits for i in h), dtype=np.int64, count=len(container))
        keep = (inside != container) & ok[container]
        container, inside = container[keep], inside[keep]
        rel = np.einsum("nij,nj->ni", inverse[container], centers[inside] - corners[container, 0])
        bary = np.column_stack([1.0 - rel.sum(axis=1), rel])
        strictly = (bary > margin).all(axis=1)
        if strictly.any():
            total += int(np.unique(inside[strictly]).size)
            if first is None:
                k = int(np.flatnonzero(strictly)[0])
                first = (int(inside[k]), int(container[k]))
    return OverlapDiagnosis(total, first)


_PROGRESS_CHUNK = 25_000   # tetraedres par lot du test de recouvrement dans `check_tetrahedra` (la barre avance a chaque lot)


def _fail(code: str, text: str) -> ApexError:
    return ApexError(f"maillage de tetraedres invalide : {text}", code=code)


def check_tetrahedra(vertices: np.ndarray, tetrahedra: np.ndarray) -> TetDiagnosis:
    """Diagnostique ; lève une `ApexError` pour tout cas fatal (valeurs impossibles, repli, recouvrement)."""
    diagnosis = diagnose_tetrahedra(vertices, tetrahedra)
    _progress.milestone(0.1)                              # R-017 : indices, valeurs et volumes verifies
    code = diagnosis.fatal_code
    if code is not None:
        raise _fail(code, f"{diagnosis.summary()} ; premier tetraedre {code} : #{diagnosis.first[code]}")
    tets = np.asarray(tetrahedra)
    sound = tets[~_repeated(tets)]                        # un indice répété est déjà compté : il fausserait les faces
    folds = find_folds(vertices, sound)
    _progress.milestone(0.45)                             # replis
    if folds.over_shared:
        raise _fail(FOLD_OVER_SHARED, f"{folds.over_shared} faces partagees par plus de 2 tetraedres : le maillage "
                    "se recouvre, le champ scalaire serait multivalue")
    if folds.same_side:
        raise _fail(FOLD_SAME_SIDE, f"{folds.same_side} faces ou les deux tetraedres voisins sont du meme cote "
                    f"(premiers : {folds.first_tets}) : le maillage se replie, le champ scalaire serait multivalue")
    overlaps = find_overlaps(vertices, sound, chunk=_PROGRESS_CHUNK)
    if overlaps.overlapping:
        raise _fail(OVERLAP, f"{overlaps.overlapping} tetraedres dont le centre est a l'interieur d'un autre "
                    f"(premier : {overlaps.first_pair}) : le maillage se recouvre, le champ scalaire serait multivalue")
    return diagnosis
