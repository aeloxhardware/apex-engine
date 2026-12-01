"""
Apercu du maillage tetraedrique pour l'interface (animation pendant le tranchage, Element Ardor).

`run_pipeline` publie le maillage des que l'etape « tetrahedralization » est finie (`publish_tet_mesh`) ; le CLI
(`slice_cli.py`) installe le rappel avec `set_tet_mesh_sink`. Sans rappel, tout est un no-op (tests, appels hors du
CLI). Rien ne change dans le calcul : l'apercu n'est qu'une copie echantillonnee des coordonnees.

Format livre au rappel : float32 contigus, `n` tetraedres x 4 sommets x (x, y, z), repere du moteur (Z vers le haut,
mm). Au plus `MAX_PREVIEW_TETS` tetraedres, tires uniformement (graine fixe : meme maillage, meme apercu).
"""
from __future__ import annotations

from typing import Callable, Optional

import numpy as np

MAX_PREVIEW_TETS = 60_000

_sink: Optional[Callable[[np.ndarray, int], None]] = None


def set_tet_mesh_sink(sink: Optional[Callable[[np.ndarray, int], None]]) -> None:
    """Rappel `sink(coords, total)` : `coords` (n, 4, 3) float32, `total` le nombre reel de tetraedres."""
    global _sink
    _sink = sink


def preview_coords(tet_vertices: np.ndarray, tetrahedra: np.ndarray, limit: int = MAX_PREVIEW_TETS) -> np.ndarray:
    """Coordonnees des sommets de chaque tetraedre retenu, (n, 4, 3) float32, n <= `limit`."""
    tets = np.asarray(tetrahedra, dtype=np.int64).reshape(-1, 4)
    if len(tets) > limit:
        keep = np.sort(np.random.default_rng(0).choice(len(tets), size=limit, replace=False))
        tets = tets[keep]
    return np.ascontiguousarray(np.asarray(tet_vertices, dtype=np.float32)[tets])


def publish_tet_mesh(tet_mesh) -> None:
    """Transmet l'apercu au rappel installe ; une erreur de l'apercu n'arrete jamais le tranchage."""
    sink = _sink
    if sink is None or tet_mesh is None:
        return
    try:
        sink(preview_coords(tet_mesh.tet_vertices, tet_mesh.tetrahedra), int(tet_mesh.tet_count))
    except Exception as exc:  # apercu seulement : journalise, jamais bloquant
        print(f"[preview] apercu du maillage tetraedrique ignore : {exc}")
