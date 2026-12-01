"""Validation des tétraèdres : volume nul, NaN, indices et valeurs délirantes sont des cas distincts, chacun son code."""
import numpy as np
import pytest

from core.errors import ApexError
from element_ardor import tet_validation as tv

# cube unité découpé en 5 tétraèdres
CUBE = np.array([[0, 0, 0], [1, 0, 0], [1, 1, 0], [0, 1, 0], [0, 0, 1], [1, 0, 1], [1, 1, 1], [0, 1, 1]], float)
TETS = np.array([[0, 1, 3, 4], [1, 2, 3, 6], [1, 4, 5, 6], [3, 4, 6, 7], [1, 3, 4, 6]])


def _with(vertices=None, tets=None):
    return (CUBE.copy() if vertices is None else vertices), (TETS.copy() if tets is None else tets)


def test_a_sound_mesh_has_no_finding():
    diagnosis = tv.check_tetrahedra(CUBE, TETS)
    assert diagnosis.counts == {} and diagnosis.degenerate == 0 and diagnosis.fatal_code is None


def test_zero_volume_is_counted_not_fatal_and_is_not_a_nan():
    vertices, tets = _with(tets=np.vstack([TETS, [[0, 1, 2, 3]]]))      # base du cube : 4 sommets coplanaires
    diagnosis = tv.check_tetrahedra(vertices, tets)
    assert diagnosis.counts == {tv.ZERO_VOLUME: 1} and diagnosis.first[tv.ZERO_VOLUME] == len(TETS)
    assert diagnosis.fatal_code is None


def test_nan_coordinate_is_fatal_with_its_own_code_not_counted_as_zero_volume():
    vertices, tets = _with()
    vertices[6, 2] = np.nan
    with pytest.raises(ApexError) as info:
        tv.check_tetrahedra(vertices, tets)
    assert info.value.code == tv.NON_FINITE_COORD
    diagnosis = tv.diagnose_tetrahedra(vertices, tets)
    assert tv.ZERO_VOLUME not in diagnosis.counts and diagnosis.counts[tv.NON_FINITE_COORD] == 4


@pytest.mark.parametrize("bad", [np.inf, -np.inf])
def test_infinite_coordinate_is_the_same_family_as_nan(bad):
    vertices, tets = _with()
    vertices[0, 0] = bad
    assert tv.diagnose_tetrahedra(vertices, tets).fatal_code == tv.NON_FINITE_COORD


def test_finite_coordinates_whose_volume_overflows_are_absurd_not_nan():
    vertices, tets = _with()
    vertices[6] = [1e200, 1e200, 1e200]
    diagnosis = tv.diagnose_tetrahedra(vertices, tets)
    assert diagnosis.fatal_code == tv.ABSURD_VOLUME and tv.NON_FINITE_COORD not in diagnosis.counts


@pytest.mark.parametrize("index", [8, 99, -1])
def test_out_of_range_index_is_fatal_and_does_not_crash_the_diagnosis(index):
    vertices, tets = _with()
    tets[2, 3] = index
    with pytest.raises(ApexError) as info:
        tv.check_tetrahedra(vertices, tets)
    assert info.value.code == tv.OUT_OF_RANGE and "#2" in str(info.value)


def test_repeated_index_and_coincident_vertices_are_two_distinct_counted_cases():
    vertices = np.vstack([CUBE, CUBE[0:1]])                              # sommet 8 = copie du sommet 0
    tets = np.vstack([TETS, [[0, 1, 3, 3]], [[0, 8, 1, 3]]])
    diagnosis = tv.check_tetrahedra(vertices, tets)
    assert diagnosis.counts == {tv.REPEATED_INDEX: 1, tv.COINCIDENT_VERTICES: 1}
    assert diagnosis.degenerate == 2


def test_fatal_priority_is_documented_order():
    vertices, tets = _with()
    vertices[6, 2] = np.nan
    tets[0, 0] = 50
    assert tv.diagnose_tetrahedra(vertices, tets).fatal_code == tv.OUT_OF_RANGE


def test_empty_mesh_is_not_an_error():
    assert tv.diagnose_tetrahedra(CUBE, np.zeros((0, 4), int)).total == 0


def test_every_code_of_the_module_is_in_the_registry_as_verified():
    from tests.test_apex_errors import _registry
    reg = _registry()
    for code in tv.ORDER:
        assert reg.codes[code].statut == "verifie", code


# ------------------------------------------------------------------ auto-intersection (champ multivalué)
def _delaunay(points: int = 300, seed: int = 1):
    from scipy.spatial import Delaunay
    verts = np.random.default_rng(seed).random((points, 3)) * 10.0
    return verts, Delaunay(verts).simplices.astype(np.int64)


def test_a_conforming_mesh_has_no_fold_and_no_overlap():
    verts, tets = _delaunay()
    assert tv.find_folds(verts, tets).folded == 0
    assert tv.find_overlaps(verts, tets).overlapping == 0
    assert tv.check_tetrahedra(verts, tets).fatal_code is None


def test_a_mirrored_half_is_a_fold_and_is_fatal():
    verts, tets = _delaunay()
    folded = verts.copy()
    up = folded[:, 2] > 5.0
    folded[up, 2] = 10.0 - folded[up, 2]                 # le haut se rabat sur le bas
    assert tv.find_folds(folded, tets).folded > 0
    with pytest.raises(ApexError) as info:
        tv.check_tetrahedra(folded, tets)
    assert info.value.code in (tv.FOLD_SAME_SIDE, tv.FOLD_OVER_SHARED, tv.OVERLAP) and "multivalue" in str(info.value)


def test_a_second_sheet_without_shared_faces_is_seen_by_the_overlap_detector_only():
    verts, tets = _delaunay()
    both = np.vstack([verts, verts + 0.37])               # deux corps qui se chevauchent, sans face commune
    both_tets = np.vstack([tets, tets + len(verts)])
    assert tv.find_folds(both, both_tets).folded == 0     # le test par faces ne peut pas la voir
    assert tv.find_overlaps(both, both_tets).overlapping > 0
    with pytest.raises(ApexError) as info:
        tv.check_tetrahedra(both, both_tets)
    assert info.value.code == tv.OVERLAP


def test_the_same_tetrahedron_twice_is_an_over_shared_face():
    verts, tets = _delaunay()
    doubled = np.vstack([tets, tets[:1]])
    assert tv.find_folds(verts, doubled).over_shared > 0
    with pytest.raises(ApexError) as info:
        tv.check_tetrahedra(verts, doubled)
    assert info.value.code == tv.FOLD_OVER_SHARED


def test_self_intersection_codes_are_registered_as_verified():
    from tests.test_apex_errors import _registry
    reg = _registry()
    for code in (tv.OVERLAP, tv.FOLD_SAME_SIDE, tv.FOLD_OVER_SHARED):
        assert reg.codes[code].statut == "verifie" and reg.codes[code].gravite == "F", code
