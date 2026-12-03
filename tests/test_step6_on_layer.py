"""Etape 6b (`element_ardor/step6_on_layer.py`, limite #101) : points generes poses sur leur isosurface."""
import numpy as np
from scipy.spatial import Delaunay

from core import line_types
from core.mesh_types import Layer, ScalarField, TetMesh
from element_ardor import step6_on_layer
from element_ardor.step6_on_layer import OnLayerOptions

PLAIN = OnLayerOptions(resample=False, split_steps=False)


def _box_field(phi):
    g = np.stack(np.meshgrid(np.linspace(0, 10, 21), np.linspace(0, 10, 21), np.linspace(0, 5, 11), indexing="ij"),
                 axis=-1).reshape(-1, 3)
    tets = Delaunay(g).simplices
    return TetMesh(tet_vertices=g, tetrahedra=tets), ScalarField(values=phi(g), gradient=np.zeros((len(tets), 3)))


def _tilted():
    return _box_field(lambda g: g[:, 2] + 0.3 * g[:, 0])          # couches inclinees : phi = z + 0.3 x


def _layer(polys, kinds):
    frame = (np.array([0.0, 0.0, 2.0]), np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]))
    return Layer(id=0, contour_3d=[], region_ids=[0], local_frame=frame, isovalue=3.0, toolpath_2d=polys,
                 toolpath_kinds=kinds)


def test_generated_points_land_on_their_layer():
    tet_mesh, field = _tilted()
    infill = np.array([[1.0, 1.0, 0.0], [5.0, 5.0, 0.0], [8.0, 2.0, 0.0]])
    wall = np.array([[0.5, 0.5, 0.7], [9.5, 0.5, 0.7]])
    layers, report = step6_on_layer.run([_layer([wall, infill], [line_types.WALL_OUTER, line_types.INFILL])],
                                        tet_mesh, field, PLAIN)
    out = layers[0].toolpath_2d
    assert np.allclose(2.0 + out[1][:, 2] + 0.3 * out[1][:, 0], 3.0, atol=1e-6)   # phi = isovaleur
    assert np.array_equal(out[0], wall)                                # paroi exterieure jamais deplacee
    assert np.array_equal(out[1][:, :2], infill[:, :2])                # dessin 2D inchange
    assert report.points == 3 and report.unresolved == 0


def test_chord_midpoints_follow_a_curved_layer():
    """Couche bombee : un long segment droit entre deux points poses est une corde ; la recoupe la fait suivre."""
    tet_mesh, field = _box_field(lambda g: g[:, 2] + 0.08 * (g[:, 0] - 5.0) ** 2)
    infill = np.array([[1.0, 5.0, 0.0], [9.0, 5.0, 0.0]])
    layers, report = step6_on_layer.run([_layer([infill], [line_types.INFILL])], tet_mesh, field,
                                        OnLayerOptions(max_segment=4.0))
    out = layers[0].toolpath_2d[0]
    mid = 0.5 * (out[1:] + out[:-1])
    sag = np.abs(2.0 + mid[:, 2] + 0.08 * (mid[:, 0] - 5.0) ** 2 - 3.0)
    assert report.inserted > 0 and sag.max() < 0.06                  # aucun milieu a plus de ~chord_tolerance
    assert np.allclose(out[:, 1], 5.0)                                 # toujours sur le meme trait (u, v)


def test_unplaceable_points_are_cut_out():
    """Point hors d'atteinte (deplacement borne) : ses segments ne sont pas imprimes, le reste l'est."""
    tet_mesh, field = _tilted()
    infill = np.array([[1.0, 1.0, 0.0], [2.0, 1.0, 0.0], [3.0, 1.0, 0.0], [4.0, 1.0, 0.0], [5.0, 1.0, 0.0]])
    layers, report = step6_on_layer.run([_layer([infill], [line_types.INFILL])], tet_mesh, field,
                                        OnLayerOptions(resample=False, max_shift=0.6))
    pieces = layers[0].toolpath_2d                                     # offsets voulus : 0.7, 0.4, 0.1, -0.2, -0.5
    assert report.clamped == 1 and report.dropped_mm > 0
    assert len(pieces) == 1 and np.allclose(pieces[0][:, 0], [2.0, 3.0, 4.0, 5.0])
    assert layers[0].toolpath_kinds == [line_types.INFILL]


def test_input_layers_are_not_mutated():
    tet_mesh, field = _tilted()
    infill = np.array([[2.0, 2.0, 0.0], [6.0, 3.0, 0.0]])
    layer = _layer([infill], [line_types.INFILL])
    step6_on_layer.run([layer], tet_mesh, field)
    assert np.array_equal(layer.toolpath_2d[0], infill) and len(layer.toolpath_2d) == 1


def test_disabled_by_default():
    from element_ardor.step6_params import Step6Params
    assert Step6Params().on_layer is False
