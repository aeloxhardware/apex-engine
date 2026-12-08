"""
Apercu du maillage tetraedrique pour l'interface (animation pendant le tranchage, Element Ardor).

`run_pipeline` publie le maillage des que l'etape « tetrahedralization » est finie (`publish_tet_mesh`), puis un
echantillon du champ de chaleur des que l'etape « field » est finie (`publish_field`) ; le CLI
(`slice_cli.py`) installe le rappel avec `set_tet_mesh_sink`. Sans rappel, tout est un no-op (tests, appels hors du
CLI). Rien ne change dans le calcul : l'apercu n'est qu'une copie echantillonnee des coordonnees.

Format livre au rappel : float32 contigus, `n` tetraedres x 4 sommets x (x, y, z), repere du moteur (Z vers le haut,
mm). Au plus `MAX_PREVIEW_TETS` tetraedres, tires uniformement (graine fixe : meme maillage, meme apercu).
"""
from __future__ import annotations

from contextvars import ContextVar
from typing import Callable, Optional

import numpy as np

MAX_PREVIEW_TETS = 60_000

# Rappels du run COURANT (variable de contexte, comme `core/runtime.py`) : aucun `global` mutable (R-030 point 3).
_sink: ContextVar[Optional[Callable[[np.ndarray, int], None]]] = ContextVar("apex_preview_tet_mesh_sink", default=None)


def set_tet_mesh_sink(sink: Optional[Callable[[np.ndarray, int], None]]) -> None:
    """Rappel `sink(coords, total)` : `coords` (n, 4, 3) float32, `total` le nombre reel de tetraedres."""
    _sink.set(sink)


def preview_coords(tet_vertices: np.ndarray, tetrahedra: np.ndarray, limit: int = MAX_PREVIEW_TETS) -> np.ndarray:
    """Coordonnees des sommets de chaque tetraedre retenu, (n, 4, 3) float32, n <= `limit`."""
    tets = np.asarray(tetrahedra, dtype=np.int64).reshape(-1, 4)
    if len(tets) > limit:
        keep = np.sort(np.random.default_rng(0).choice(len(tets), size=limit, replace=False))
        tets = tets[keep]
    return np.ascontiguousarray(np.asarray(tet_vertices, dtype=np.float32)[tets])


def publish_tet_mesh(tet_mesh) -> None:
    """Transmet l'apercu au rappel installe ; une erreur de l'apercu n'arrete jamais le tranchage."""
    sink = _sink.get()
    if sink is None or tet_mesh is None:
        return
    try:
        sink(preview_coords(tet_mesh.tet_vertices, tet_mesh.tetrahedra), int(tet_mesh.tet_count))
    except Exception as exc:  # apercu seulement : journalise, jamais bloquant
        print(f"[preview] apercu du maillage tetraedrique ignore : {exc}")


# --- Etape « field » : diffusion de la chaleur depuis le plateau ----------------------------------------------------

MAX_FIELD_SAMPLES = 20_000

_field_sink: ContextVar[Optional[Callable[[np.ndarray, np.ndarray], None]]] = ContextVar(
    "apex_preview_field_sink", default=None)


def set_field_sink(sink: Optional[Callable[[np.ndarray, np.ndarray], None]]) -> None:
    """Rappel `sink(samples, start)` : `samples` (n, 7) float32 = centre du tetraedre (x, y, z), valeur du champ au
    centre, gradient du champ (gx, gy, gz), repere moteur ; `start` (3,) float64 = point de depart de la chaleur
    (centre des noeuds ou le champ est minimal : le contact avec le plateau). `None` : no-op."""
    _field_sink.set(sink)


def field_samples(tet_mesh, scalar_field, limit: int = MAX_FIELD_SAMPLES) -> tuple[np.ndarray, np.ndarray]:
    """Echantillon du champ par tetraedre (au plus `limit`, graine fixe) et point de depart de la chaleur."""
    vertices = np.asarray(tet_mesh.tet_vertices, dtype=np.float64)
    tets = np.asarray(tet_mesh.tetrahedra, dtype=np.int64).reshape(-1, 4)
    values = np.asarray(scalar_field.values, dtype=np.float64)
    gradient = np.asarray(scalar_field.gradient, dtype=np.float64).reshape(-1, 3)
    keep = np.arange(len(tets))
    if len(tets) > limit:
        keep = np.sort(np.random.default_rng(0).choice(len(tets), size=limit, replace=False))
    centers = vertices[tets[keep]].mean(axis=1)
    samples = np.column_stack([centers, values[tets[keep]].mean(axis=1), gradient[keep]])
    span = float(np.ptp(values)) or 1.0
    start = vertices[values <= values.min() + 1e-6 * span].mean(axis=0)
    return np.ascontiguousarray(samples, dtype=np.float32), start


def publish_field(tet_mesh, scalar_field) -> None:
    """Transmet l'echantillon du champ au rappel installe ; une erreur de l'apercu n'arrete jamais le tranchage."""
    sink = _field_sink.get()
    if sink is None or tet_mesh is None or scalar_field is None or scalar_field.gradient is None:
        return
    try:
        sink(*field_samples(tet_mesh, scalar_field))
    except Exception as exc:  # apercu seulement : journalise, jamais bloquant
        print(f"[preview] apercu du champ ignore : {exc}")
