"""Part de la barre de l'etape « layers » (extraction, projection de coque, sections planes, ordre) : R-017.

Les poids sont des TEMPS MESURES (death, resolution 1,5, `scripts`-equivalent : `run_pipeline` avec un rappel de
progression), pas des durees promises : ils ne servent qu'a repartir la barre pour que chaque phase avance a une
vitesse comparable. La progression DANS une phase, elle, est reelle (couches, lots de points, convergence du
solveur). L'ordre contraint par la tete (opt-in) n'a pas ete mesure : poids estime."""
from __future__ import annotations

from core import progress as _progress

#           extraction, coque 5c, sections 5d, ordre 5b
_PYTHON = (2.0, 9.0, 4.0, 3.0)    # death : 2 s, 9 s, 4 s
_NATIVE = (1.0, 0.5, 5.0, 3.0)    # death : 0,8 s, 0,1 s, 4,8 s (coque et extraction natives)


def layers_stage_bounds(skin_projection, planar_sections, collision_order, native: bool) -> dict:
    """`{phase: (lo, hi)}` pour `core.progress.phase` ; une phase absente de l'execution a une largeur nulle."""
    extract, skin, planar, order = _NATIVE if native else _PYTHON
    return _progress.split({
        "extract": extract, "skin": skin if skin_projection is not None else 0.0,
        "planar": planar if planar_sections is not None else 0.0,
        "order": order if collision_order is not None else 0.0})
