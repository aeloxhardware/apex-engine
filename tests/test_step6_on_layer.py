"""Etape 6b (`element_ardor/step6_on_layer.py`, limite #101) : points generes poses sur leur isosurface."""
import numpy as np
from scipy.spatial import Delaunay

from core import line_types
from core.mesh_types import Layer, ScalarField, TetMesh
from element_ardor import step6_on_layer


def _box_field():
    g = np.stack(np.meshgrid(np.linspace(0, 10, 11), np.linspace(0, 10, 11), np.linspace(0, 5, 6), indexing="ij"),
                 axis=-1).reshape(-1, 3)
    tets = Delaunay(g).simplices
    values = g[:, 2] + 0.3 * g[:, 0]                     # couches inclinees : phi = z + 0.3 x
    return TetMesh(tet_vertices=g, tetrahedra=tets), ScalarField(values=values, gradient=np.zeros((len(tets), 3)))


def _layer(polys, kinds):
    frame = (np.array([0.0, 0.0, 2.0]), np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]))
    return Layer(id=0, contour_3d=[], region_ids=[0], local_frame=frame, isovalue=3.0, toolpath_2d=polys,
                 toolpath_kinds=kinds)


def test_generated_points_land_on_their_layer():
    tet_mesh, field = _box_field()
    infill = np.array([[1.0, 1.0, 0.0], [5.0, 5.0, 0.0], [8.0, 2.0, 0.0]])
    wall = np.array([[0.5, 0.5, 0.7], [9.5, 0.5, 0.7]])
    layers, report = step6_on_layer.run([_layer([wall, infill], [line_types.WALL_OUTER, line_types.INFILL])],
                                        tet_mesh, field)
    out = layers[0].toolpath_2d
    z = 2.0 + out[1][:, 2]
    assert np.allclose(z + 0.3 * out[1][:, 0], 3.0, atol=1e-6)        # phi = isovaleur
    assert np.array_equal(out[0], wall)                                # paroi exterieure jamais deplacee
    assert np.array_equal(out[1][:, :2], infill[:, :2])                # dessin 2D inchange
    assert report.points == 3 and report.unresolved == 0


def test_input_layers_are_not_mutated():
    tet_mesh, field = _box_field()
    infill = np.array([[2.0, 2.0, 0.0], [3.0, 3.0, 0.0]])
    layer = _layer([infill], [line_types.INFILL])
    step6_on_layer.run([layer], tet_mesh, field)
    assert np.array_equal(layer.toolpath_2d[0], infill)


def test_disabled_by_default():
    from element_ardor.step6_params import Step6Params
    assert Step6Params().on_layer is False
