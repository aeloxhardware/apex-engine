"""Couches planes partout ou l'impression plane suffit (element_ardor/step4_planar.py), sur des maillages synthetiques
passes par le vrai pipeline (etapes 1 a 3)."""
from __future__ import annotations

import os
import tempfile

import numpy as np
import pytest
import trimesh

from element_ardor import step4_planar as P
from element_ardor.step1_ingest import run as ingest_run
from element_ardor.step2_overhang import OverhangParams, run as overhang_run
from element_ardor.step3_segmentation import SegmentationParams, run as segmentation_run
from element_ardor.step4_field_solver import FieldSolverParams, _identify_platform_nodes, run as field_run

UP = np.array([0.0, 0.0, 1.0])


def _data(mesh: trimesh.Trimesh, resolution: float = 1.5):
    mesh.apply_translation([0, 0, -mesh.bounds[0][2]])
    with tempfile.NamedTemporaryFile(suffix=".stl", delete=False) as f:
        path = f.name
    mesh.export(path)
    try:
        mesh_data, tet_mesh, _ = ingest_run(path, resolution=resolution)
    finally:
        os.unlink(path)
    om = overhang_run(mesh_data, OverhangParams())
    rdg = segmentation_run(mesh_data, om, SegmentationParams(platform_z=0.0, platform_contact_tolerance=0.3))
    return mesh_data, tet_mesh, om, rdg


def _inputs(data) -> P.FieldInputs:
    md, tm, om, rdg = data
    return P.FieldInputs(tm, md, None, None, _identify_platform_nodes(tm, md, rdg), rdg.platform_contact_faces)


def _box(ext, at):
    b = trimesh.creation.box(extents=ext)
    b.apply_translation(at)
    return b


def test_a_box_needs_no_tilt_and_its_field_is_the_height():
    data = _data(_box([10, 10, 10], [0, 0, 5]))
    assert len(P.tilt_points(_inputs(data), P.PlanarParams(), UP)) == 0
    md, tm, om, rdg = data
    sf = field_run(tm, md, om, rdg, FieldSolverParams(planar=P.PlanarParams()))
    z = tm.tet_vertices[:, 2]
    assert np.max(np.abs(sf.values - (z - z.min()))) < 0.02


def test_a_bridge_between_two_pillars_is_printed_flat():
    """Plafond de 12 mm tendu entre deux piliers : un pont, aucune inclinaison."""
    mesh = trimesh.util.concatenate([_box([3, 6, 10], [-7.5, 0, 5]), _box([3, 6, 10], [7.5, 0, 5])])
    mesh = mesh.union(_box([18, 6, 2], [0, 0, 11]), engine="manifold")
    assert len(P.tilt_points(_inputs(_data(mesh)), P.PlanarParams(), UP)) == 0


def test_a_cantilever_needs_tilt_under_its_free_end():
    """Bras de 12 mm en porte-a-faux (appui d'un seul cote) : a incliner au-dela de la levre."""
    mesh = _box([4, 4, 14], [0, 0, 7]).union(_box([16, 4, 3], [6, 0, 15.5]), engine="manifold")
    pts = P.tilt_points(_inputs(_data(mesh)), P.PlanarParams(), UP)
    assert len(pts) > 0
    assert pts[:, 0].max() > 8.0                       # vers le bout libre
    assert np.all(pts[:, 0] > 2.0 + P.PlanarParams().lip - 0.3)   # pas sur la levre contre le pilier


def test_a_small_lip_and_a_gentle_slope_are_printed_flat():
    """Rebord de 0,8 mm (levre, 1,13 mm aux coins) et pente a 45 deg : imprimables a plat."""
    lip = _box([10, 10, 8], [0, 0, 4]).union(_box([11.6, 11.6, 1], [0, 0, 8.5]), engine="manifold")
    assert len(P.tilt_points(_inputs(_data(lip)), P.PlanarParams(), UP)) == 0
    from shapely.geometry import Polygon
    slope = trimesh.creation.extrude_polygon(Polygon([(0, 0), (4, 0), (10, 6), (0, 6)]), 6.0)   # profil en (x, z)
    slope.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
    assert len(P.tilt_points(_inputs(_data(slope)), P.PlanarParams(), UP)) == 0


def test_first_layers_stay_flat_and_weight_is_smooth():
    mesh = _box([4, 4, 14], [0, 0, 7]).union(_box([16, 4, 3], [6, 0, 15.5]), engine="manifold")
    data = _data(mesh)
    inputs = _inputs(data)
    w = P.tilt_weight(inputs, P.PlanarParams(), UP)
    tm = data[1]
    c = tm.tet_vertices[tm.tetrahedra].mean(axis=1)
    assert np.all(w[c[:, 2] < P.PlanarParams().flat_height] == 0.0)
    assert w.max() > 0.99 and 0.0 <= w.min()


def test_a_detached_piece_is_placed_at_its_height():
    """Eclat du maillage sans noeud du plateau (haut du porte-canne d'un Benchy TetraNet) : il prend la valeur du noeud
    ancre le plus proche plus l'ecart de hauteur. Avant, il gardait le champ de la chaleur, 0 la ou elle n'arrive pas :
    l'eclat tombait dans la premiere couche."""
    from core.mesh_types import TetMesh
    from element_ardor.step4_planar import _place_unanchored
    base = np.array([[0, 0, 0], [1, 0, 0], [0, 1, 0], [0, 0, 1]], dtype=float)
    chip = base * 0.5 + [0.0, 0.0, 3.0]
    tm = TetMesh(tet_vertices=np.vstack([base, chip]), tetrahedra=np.array([[0, 1, 2, 3], [4, 5, 6, 7]]))
    phi = np.array([0.0, 0.0, 0.0, 1.0, 0.0, 0.0, 0.0, 0.0])          # la chaleur n'atteint pas l'eclat
    out = _place_unanchored(tm, np.array([0, 1, 2]), phi, np.array([0.0, 0.0, 1.0]))
    assert np.allclose(out[:4], phi[:4])
    assert np.allclose(out[4:], tm.tet_vertices[4:, 2])               # 1 + (z - 1) : la hauteur


def test_layers_are_flat_under_a_top_only_where_a_bridge_tilts_them():
    """Relief facon Aeolis (limite #103) : sous un dessus, l'inclinaison due a un PONT (eventail, limite #97) est retiree
    sur `top_depth` mm ; celle d'un porte-a-faux reste (bras en L : l'aplatir l'imprimait a plat dans le vide)."""
    from dataclasses import replace
    flat = replace(P.PlanarParams(), top_depth=1.0, top_ramp=0.5)
    arm = _box([4, 4, 14], [0, 0, 7]).union(_box([16, 4, 3], [6, 0, 15.5]), engine="manifold")
    inputs = _inputs(_data(arm))
    need, _sup, bridges = P._tilt_geometry(inputs, flat, UP)
    w_need = P.tilt_weight(inputs, flat, UP, need)
    w = P.tilt_weight(inputs, flat, UP, np.vstack([need, bridges]))
    assert np.array_equal(P.flatten_under_tops(inputs, P.PlanarParams(), UP, w, w_need), w)   # top_depth = 0
    assert np.all(P.flatten_under_tops(inputs, flat, UP, w, w_need) >= w_need)
    bridge = trimesh.util.concatenate([_box([3, 6, 10], [-7.5, 0, 5]), _box([3, 6, 10], [7.5, 0, 5])])
    bridge = bridge.union(_box([18, 6, 2], [0, 0, 11]), engine="manifold")
    data = _data(bridge)
    inputs = _inputs(data)
    need, _sup, bridges = P._tilt_geometry(inputs, flat, UP)
    assert len(need) == 0 and len(bridges) > 0
    w = P.tilt_weight(inputs, flat, UP, bridges)
    out = P.flatten_under_tops(inputs, flat, UP, w, np.zeros(len(w)))
    tm = data[1]
    c = tm.tet_vertices[tm.tetrahedra].mean(axis=1)
    slab = (c[:, 2] > 11.2) & (np.abs(c[:, 0]) < 4.0)          # a moins de 0,8 mm du dessus du pont
    assert w[slab].max() > 0.5 and np.all(out[slab] == 0.0)
