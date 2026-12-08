"""Débit du relief façon Aeolis (limite #103) : `Layer.toolpath_flow` (étape 6) -> étape 7 -> `ToolpathPoint.extrusion`
(étape 8) -> E du G-code.

Le facteur porte sur le cordon qui ARRIVE à chaque point. Les tests donnent à chaque point un facteur qui dépend de sa
seule position (fonction lisse), ce qui vérifie l'alignement quel que soit le redécoupage par couleur. Chaque test
qui touche au natif est joué dans les deux positions du commutateur ; sans `toolpath_flow`, rien ne change.
"""
from __future__ import annotations

import dataclasses
import re

import numpy as np
import pytest
import trimesh

from config.machine_profiles import load_machine_profile
from core import _cpp, runtime
from core.mesh_types import Layer, PrintPass, PrintSchedule
from element_ardor import step8_machine_toolpath as s8
from element_ardor.step6_toolpath2d import _lift_to_3d
from element_ardor.step7_scheduling import Step7Params, run as scheduling_run


@pytest.fixture
def restore_switch():
    previous = _cpp.set_enabled(None)
    yield
    _cpp.set_enabled(previous)


def _factor(points_3d: np.ndarray) -> np.ndarray:
    """Facteur de débit d'un point, fonction lisse de sa seule position (dans [0,55 ; 0,95])."""
    p = np.asarray(points_3d, dtype=float)
    return 0.75 + 0.2 * np.sin(0.37 * p[:, 0] + 0.61 * p[:, 1] + 0.23 * p[:, 2])


def _with_flow(layers: list[Layer]) -> list[Layer]:
    return [dataclasses.replace(L, toolpath_flow=[_factor(_lift_to_3d(np.asarray(p, dtype=float), L.local_frame))
                                                  for p in L.toolpath_2d]) for L in layers]


@pytest.fixture(scope="module")
def box_pipeline():
    from test_step7_scheduling import _pipeline_through_step6
    mesh = trimesh.creation.box(extents=[10, 10, 10]).subdivide().subdivide()
    return _pipeline_through_step6(mesh, platform_z=-5.0)


def _lateral_paint(mesh_data):
    from test_step7_scheduling import _lateral_color_map
    return _lateral_color_map(mesh_data, split_x=0.0)


# --- étape 7 ------------------------------------------------------------------------------------------------------


@pytest.mark.parametrize("native", [False, True])
@pytest.mark.parametrize("paint", [False, True])
def test_step7_keeps_each_point_with_its_factor(box_pipeline, restore_switch, native, paint):
    if native and not (_cpp.available() and hasattr(_cpp.module(), "schedule_layers")):
        pytest.skip("noyau natif sans schedule_layers")
    mesh_data, tet_mesh, regions, field, layers = box_pipeline
    _cpp.set_enabled(native)
    color_map = _lateral_paint(mesh_data) if paint else None
    colored, _schedule = scheduling_run(_with_flow(layers), mesh_data, tet_mesh, color_map, regions, field,
                                        Step7Params(surface_color_distance=0.5))
    before = sum(len(L.toolpath_2d) for L in layers)
    after = sum(len(L.toolpath_2d) for L in colored)
    if paint:
        assert after > before, "la peinture latérale doit redécouper des polylignes (garde anti-faux-vert)"
    for L in colored:
        assert L.toolpath_flow is not None and len(L.toolpath_flow) == len(L.toolpath_2d)
        for poly, flow in zip(L.toolpath_2d, L.toolpath_flow):
            np.testing.assert_allclose(flow, _factor(_lift_to_3d(np.asarray(poly, dtype=float), L.local_frame)),
                                       rtol=0, atol=1e-12)


def test_step7_without_flow_stays_without_flow(box_pipeline, restore_switch):
    mesh_data, tet_mesh, regions, field, layers = box_pipeline
    _cpp.set_enabled(False)
    colored, _ = scheduling_run(layers, mesh_data, tet_mesh, _lateral_paint(mesh_data), regions, field,
                                Step7Params(surface_color_distance=0.5))
    assert all(L.toolpath_flow is None for L in colored)


# --- étape 8 ------------------------------------------------------------------------------------------------------


def _line(n: int, y: float = 0.0) -> np.ndarray:
    return np.column_stack([np.arange(n, dtype=float), np.full(n, y), np.zeros(n)])


@pytest.mark.parametrize("native", [False, True])
def test_step8_raw_points_take_the_factor_of_their_point(restore_switch, native):
    if native and not (_cpp.available() and hasattr(_cpp.module(), "build_raw_points")):
        pytest.skip("noyau natif sans build_raw_points")
    _cpp.set_enabled(native)
    frame = (np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]))
    layer = Layer(id=7, contour_3d=[], region_ids=[], local_frame=frame, toolpath_2d=[_line(3), _line(4, 1.0)],
                  toolpath_flow=[np.array([1.0, 0.5, 0.75]), None])
    schedule = PrintSchedule(passes=[PrintPass(segments=[(7, 0), (7, 1)], color_id=None, is_hole_fill=False,
                                               layer_range=(0, 0), deferred_regions=[])])
    raw = s8._iter_schedule_points(schedule, {7: layer}, s8.Step8Params())
    assert s8.apply_flow(raw, {7: layer}) == 3
    assert raw.extrusion.tolist() == [1.0, 0.5, 0.75, 0.0, 1.0, 1.0, 1.0, 1.0]


def test_step8_native_assembly_takes_the_same_factors_as_python(box_pipeline, restore_switch):
    """Assemblage natif (`build_raw_points`) contre Python sur de vraies couches : memes blocs, memes debits."""
    if not (_cpp.available() and hasattr(_cpp.module(), "build_raw_points")):
        pytest.skip("noyau natif sans build_raw_points")
    mesh_data, tet_mesh, regions, field, layers = box_pipeline
    _cpp.set_enabled(False)
    colored, schedule = scheduling_run(_with_flow(layers), mesh_data, tet_mesh, None, regions, field, Step7Params())
    by_id = {L.id: L for L in colored}
    out = {}
    for native in (False, True):
        _cpp.set_enabled(native)
        raw = s8._iter_schedule_points(schedule, by_id, s8.Step8Params())
        placed = s8.apply_flow(raw, by_id)
        out[native] = (raw, placed)
    (py, n_py), (nat, n_nat) = out[False], out[True]
    assert n_py == n_nat == int((~py.is_travel).sum()) > 50
    np.testing.assert_array_equal(nat.is_travel, py.is_travel)
    np.testing.assert_array_equal(nat.layer_id, py.layer_id)
    np.testing.assert_array_equal(nat.segment_index, py.segment_index)
    np.testing.assert_allclose(nat.position, py.position, rtol=0, atol=1e-12)
    np.testing.assert_array_equal(nat.extrusion, py.extrusion)


def test_step8_never_guesses_a_factor(restore_switch):
    """Facteurs mal alignés, nuls ou non finis : le bloc garde 1 (un point imprimé à débit nul serait un trajet)."""
    _cpp.set_enabled(False)
    frame = (np.zeros(3), np.array([1.0, 0, 0]), np.array([0, 1.0, 0]))
    schedule = PrintSchedule(passes=[PrintPass(segments=[(1, 0), (1, 1), (1, 2)], color_id=None, is_hole_fill=False,
                                               layer_range=(0, 0), deferred_regions=[])])
    layer = Layer(id=1, contour_3d=[], region_ids=[], local_frame=frame,
                  toolpath_2d=[_line(3), _line(3, 1.0), _line(3, 2.0)],
                  toolpath_flow=[np.array([0.5, 0.5]), np.array([1.0, 0.0, 1.0]), np.array([1.0, np.nan, 2.0])])
    raw = s8._iter_schedule_points(schedule, {1: layer}, s8.Step8Params())
    assert s8.apply_flow(raw, {1: layer}) == 0
    assert set(raw.extrusion.tolist()) == {0.0, 1.0}


@pytest.mark.parametrize("native", [False, True])
def test_step8_toolpath_extrusion_is_the_factor(box_pipeline, restore_switch, native):
    """Étape 8 complète : chaque point imprimé porte le facteur de sa position, les trajets 0 ; positions et angles
    identiques au tranchage sans débit."""
    mesh_data, tet_mesh, regions, field, layers = box_pipeline
    machine = load_machine_profile("apex-xyzab", with_toolhead=False)
    with runtime.use(runtime.RuntimeOptions(native=native)):
        colored, schedule = scheduling_run(_with_flow(layers), mesh_data, tet_mesh, None, regions, field, Step7Params())
        plain, plain_schedule = scheduling_run(layers, mesh_data, tet_mesh, None, regions, field, Step7Params())
        tp, _ = s8.run(colored, schedule, machine, s8.Step8Params())
        ref, _ = s8.run(plain, plain_schedule, machine, s8.Step8Params())
    pos = np.array([p.position for p in tp.points])
    ext = np.array([p.extrusion for p in tp.points])
    ref_ext = np.array([p.extrusion for p in ref.points])
    assert set(ref_ext.tolist()) <= {0.0, 1.0}
    np.testing.assert_array_equal(pos, np.array([p.position for p in ref.points]))
    np.testing.assert_array_equal(np.array([p.axis_angles for p in tp.points]),
                                  np.array([p.axis_angles for p in ref.points]))
    printing = ref_ext > 0
    assert printing.sum() > 50 and (~printing).sum() > 0
    assert np.all(ext[~printing] == 0.0)
    np.testing.assert_allclose(ext[printing], _factor(pos[printing]), rtol=0, atol=1e-9)


# --- export -------------------------------------------------------------------------------------------------------

_E = re.compile(r"\bE(-?\d+(?:\.\d+)?)")


def _printed_e(lines: list[str]) -> np.ndarray:
    """E apporté par chaque mouvement imprimé (ligne de mouvement avec E), dans l'ordre ; rétractions déduites."""
    last, out = 0.0, []
    for line in lines:
        code = line.split(";", 1)[0]
        m = _E.search(code)
        if not m:
            continue
        e = float(m.group(1))
        if re.search(r"\b[XYZ]-?\d", code):
            out.append(e - last)
        last = e
    return np.array(out)


def _e_tolerance(factor: np.ndarray) -> float:
    """E cumule ecrit a `decimals` chiffres : chaque apport lu est a une unite pres, celui de reference aussi (fois le
    facteur)."""
    from file_io.gcode_export import GcodeParams
    return (1.0 + float(np.max(factor))) * 10.0 ** -GcodeParams().decimals * 1.01


def _flow_toolpath(n: int = 40) -> tuple[dict, np.ndarray]:
    """Ligne droite (pas de 1 mm) à angles fixes, deux trajets à vide ; facteurs variés sur les points imprimés."""
    pos = np.column_stack([np.arange(n, dtype=float), np.full(n, 5.0), np.full(n, 2.0)])
    ext = np.ones(n)
    ext[[0, 15, 30]] = 0.0
    factor = np.where(ext > 0, 0.5 + 0.05 * (np.arange(n) % 21), 0.0)
    return {"position": pos, "axis_angles": np.zeros((n, 2)), "extrusion": ext}, factor


def _xyzab_export(tp: dict, native: bool):
    from file_io.gcode_export import GcodeParams, export_gcode
    machine = load_machine_profile("apex-xyzab", with_toolhead=False)
    with runtime.use(runtime.RuntimeOptions(native=native)):
        return export_gcode(tp, machine, GcodeParams())


@pytest.mark.parametrize("native", [False, True])
def test_xyzab_e_is_proportional_to_the_factor(native):
    if native and not (_cpp.available() and hasattr(_cpp.module(), "gcode_xyzab_body")):
        pytest.skip("noyau C++ sans gcode_xyzab_body")
    tp, factor = _flow_toolpath()
    ref_lines, ref_rep = _xyzab_export(tp, native)
    flow_lines, flow_rep = _xyzab_export(dict(tp, extrusion=factor), native)
    ref_e, flow_e = _printed_e(ref_lines), _printed_e(flow_lines)
    printing = np.flatnonzero(tp["extrusion"][1:] > 0) + 1
    assert len(ref_e) == len(flow_e) == len(printing)
    np.testing.assert_allclose(flow_e, ref_e * factor[printing], rtol=0, atol=_e_tolerance(factor))
    assert flow_rep.filament_mm == pytest.approx(ref_rep.filament_mm * factor[printing].mean(), rel=1e-9)
    assert flow_rep.moves == ref_rep.moves and flow_rep.print_time_s == ref_rep.print_time_s


def _polar_export(tp: dict, native: bool):
    import main
    from file_io.gcode_export import GcodeParams, export_gcode
    machine = main._default_machine_profile()
    machine = dataclasses.replace(machine, kinematics="polar", nozzle_model=None)
    _cpp.set_enabled(native)
    return export_gcode(tp, machine, GcodeParams(max_tip_deviation=None))


def _polar_toolpath():
    from test_cpp_equivalence_mesh import _random_machine_toolpath
    tp = _random_machine_toolpath(5)
    rng = np.random.default_rng(5)
    factor = np.where(tp["extrusion"] > 0, rng.uniform(0.5, 1.5, len(tp["extrusion"])), 0.0)
    return tp, factor


def test_polar_python_e_is_proportional_to_the_factor(restore_switch):
    tp, factor = _polar_toolpath()
    ref_lines, ref_rep = _polar_export(tp, native=False)
    flow_lines, flow_rep = _polar_export(dict(tp, extrusion=factor), native=False)
    ref_e, flow_e = _printed_e(ref_lines), _printed_e(flow_lines)
    printing = np.flatnonzero(tp["extrusion"][1:] > 0) + 1
    assert len(ref_e) == len(flow_e) == len(printing)
    np.testing.assert_allclose(flow_e, ref_e * factor[printing], rtol=0, atol=_e_tolerance(factor))
    assert flow_rep.filament_mm == pytest.approx(float((ref_e * factor[printing]).sum()), rel=1e-3)


def test_polar_native_falls_back_to_python_for_a_modulated_flow(restore_switch, monkeypatch):
    """Le corps natif polaire ne lit que le signe de `extrusion` : avec un débit modulé, c'est le Python qui écrit."""
    if not (_cpp.available() and hasattr(_cpp.module(), "export_gcode_body")):
        pytest.skip("noyau natif sans export_gcode_body")
    from file_io import gcode_export as G
    tp, factor = _polar_toolpath()
    assert not G.needs_python_flow(tp["extrusion"]) and G.needs_python_flow(factor)
    left = []                                   # points laisses au Python par le corps natif, a chaque export
    native_body = G._GcodeWriter.native_body
    monkeypatch.setattr(G._GcodeWriter, "native_body", lambda self, *a: left.append(native_body(self, *a)) or left[-1])
    modulated = dict(tp, extrusion=factor)
    assert _polar_export(modulated, native=True)[0] == _polar_export(modulated, native=False)[0]
    assert left[0] == len(factor)               # natif demande, Python ecrit tout
    # garde anti-faux-vert : sans debit module, le natif ecrit bien lui-meme (meme texte que le Python)
    assert _polar_export(tp, native=True)[0] == _polar_export(tp, native=False)[0]
    assert left[2] == 0
