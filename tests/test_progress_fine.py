"""R-017 : progression FINE des etapes « field » et « layers » (noyau natif de la chaleur, gradient conjugue,
projection de coque 5c, sections planes 5d). La barre avance par fractions REELLES et croissantes, jamais d'un
bloc, et le resultat du calcul ne depend pas de la presence d'un rappel."""
from __future__ import annotations

import numpy as np
import pytest
import trimesh
from test_cpp_equivalence import restore_switch  # noqa: F401  (fixture)
from test_cpp_equivalence_spatial import _step4_inputs
from test_step5c_skin_projection import _layer, _loop_on_box, _mesh_data

from core import _cpp, progress
from element_ardor import step5c_skin_projection as s5c
from element_ardor.step4_field_solver import (
    FieldSolverParams, _compute_shape_gradients, _heat_method_distance,
)


@pytest.fixture
def got():
    seen: list[float] = []
    progress.begin(seen.append)
    yield seen
    progress.end()


def _heat_inputs(solver: str):
    _mesh_data_, tet_mesh, _overhang, _regions = _step4_inputs(resolution=2.0)
    shape_gradients, volumes = _compute_shape_gradients(tet_mesh)
    z = tet_mesh.tet_vertices[:, 2]
    sources = np.flatnonzero(z < z.min() + 1e-6)
    params = FieldSolverParams(convergence_tolerance=1e-10, max_solver_iterations=20000,
                               direct_solve_node_threshold=10**9 if solver == "direct" else 1)
    return tet_mesh, shape_gradients, volumes, sources, params


def _assert_fine(fractions: list[float], minimum: int):
    assert len(fractions) >= minimum, f"progression trop grossiere : {fractions}"
    assert fractions == sorted(fractions), "la progression doit etre croissante"
    assert all(0.0 <= f <= 1.0 for f in fractions)


@pytest.mark.parametrize("native", [False, True])
def test_heat_method_reports_real_progress_inside_the_solvers(native, restore_switch):  # noqa: F811
    if native and not (_cpp.available() and "progress" in (_cpp.module().heat_method_distance.__doc__ or "")):
        pytest.skip("apex_core non recompile avec la progression")
    tet_mesh, shape_gradients, volumes, sources, params = _heat_inputs("cg")
    _cpp.set_enabled(native)
    calls: list[float] = []
    with_callback = _heat_method_distance(tet_mesh, shape_gradients, volumes, sources, params, on_progress=calls.append)
    without = _heat_method_distance(tet_mesh, shape_gradients, volumes, sources, params)
    _assert_fine(calls, minimum=6)                    # plusieurs pas DANS les resolutions, pas deux jalons
    assert calls[-1] > 0.9
    assert np.array_equal(with_callback, without)     # le rappel ne change rien au resultat


def test_heat_method_direct_solver_still_reports_its_stages(restore_switch):  # noqa: F811
    tet_mesh, shape_gradients, volumes, sources, params = _heat_inputs("direct")
    _cpp.set_enabled(False)
    calls: list[float] = []
    _heat_method_distance(tet_mesh, shape_gradients, volumes, sources, params, on_progress=calls.append)
    _assert_fine(calls, minimum=3)


def test_phases_nest_inside_their_parent(got):
    with progress.phase(0.5, 1.0):
        with progress.phase(0.0, 0.5):
            progress.milestone(0.5)
    assert got == [pytest.approx(0.625)]
    progress.milestone(0.9)                           # hors phase : echelle pleine, comme avant
    assert got[-1] == pytest.approx(0.9)


def test_split_shares_the_bar_between_active_phases():
    bounds = progress.split({"a": 6.0, "b": 0.0, "c": 2.0})
    assert bounds["a"] == (0.0, 0.75) and bounds["b"] == (0.75, 0.75) and bounds["c"] == (0.75, 1.0)


def test_skin_projection_reports_per_batch_and_does_not_change_its_result(got, monkeypatch):
    box = trimesh.creation.box(extents=[10, 10, 10], transform=trimesh.transformations.translation_matrix([5, 5, 5]))
    layers = [_layer([_loop_on_box(0.15, points_per_side=400)], layer_id=i) for i in range(3)]
    monkeypatch.setattr(s5c, "_PROGRESS_CHUNK", 200)
    monkeypatch.setattr(progress, "MIN_INTERVAL", 0.0)
    out, _ = s5c.run(layers, _mesh_data(box), s5c.SkinProjectionParams())
    _assert_fine(got, minimum=10)
    monkeypatch.setattr(s5c, "_PROGRESS_CHUNK", 10**9)
    reference, _ = s5c.run(layers, _mesh_data(box), s5c.SkinProjectionParams())
    assert all(np.array_equal(a.contour_3d[0], b.contour_3d[0]) for a, b in zip(out, reference))
