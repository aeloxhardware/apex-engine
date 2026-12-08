"""Export G-code CONTROLE d'un resultat de tranchage (deplace de `main.py` le 2026-12-08, limite #103 : main.py est a
800 lignes ; `main.export_gcode_checked` reste l'adresse publique, reexportee)."""
from __future__ import annotations

from typing import Optional

import numpy as np

from core import progress as _core_progress
from core.mesh_types import ToolpathMachine


def export_gcode_checked(toolpath: ToolpathMachine, params, out_path: str,
                         pivot_to_tip: Optional[float] = None, check_travel: bool = True,
                         gcode_params=None):
    """Export G-code controle (comme scripts/export_model_gcode.py) : pointe jamais
    sous le plateau (`strict`), hauteur mini de la VRAIE tete selon B pour les
    degagements, L = derniere valeur de config/pivot_to_tip.json sinon 46 mm.
    `gcode_params` : `GcodeParams` complets (requete de tranchage) ; sinon les defauts d'Apex.
    `check_travel` : degagements controles contre la matiere deja deposee
    (`material_travel_check`, comme la chaine de recherche), en natif si actif."""
    from file_io.gcode_export import (GcodeParams, export_gcode, head_zlow_from_table, material_travel_check,
                                      toolpath_arrays)
    from file_io.pivot_length import current_pivot_to_tip
    from element_ardor import step9_collision_sim as s9
    machine, sim = params.machine_profile, params.collision
    if pivot_to_tip is None:
        pivot_to_tip, _origin = current_pivot_to_tip()
    head_zlow = None
    polar = getattr(machine, "kinematics", "polar") == "polar"     # table par B, degagements : machine polaire seule
    if machine.nozzle_model is not None and polar:
        head = s9._filter_nozzle_contact_zone(s9._surface_sample_points(machine.nozzle_model, sim.toolhead_sample_spacing),
                                              sim.nozzle_contact_clearance)
        lo_b, hi_b = machine.rotation_axes[1].angle_range_deg
        grid_b = np.arange(lo_b, hi_b + 1e-9, 0.5)
        zlow = np.array([s9._positioned_toolhead_vertices(head, np.zeros(3), [0.0, float(b)], machine.rotation_axes)
                         [:, 2].min() for b in grid_b])
        head_zlow = head_zlow_from_table(grid_b, zlow)
    _core_progress.milestone(0.15)           # R-017 : hauteur mini de la tete par B
    gp = gcode_params if gcode_params is not None else GcodeParams(pivot_to_tip=pivot_to_tip, strict=True)
    arrays = toolpath_arrays(toolpath)
    travel_check = material_travel_check(arrays, machine, gp) if check_travel and polar else None
    _core_progress.milestone(0.4)            # degagements controles ; reste l'ecriture du fichier
    return export_gcode(arrays, machine, gp, out_path, head_zlow=head_zlow, travel_check=travel_check)
