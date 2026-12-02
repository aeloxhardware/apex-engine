"""Apercu du maillage tetraedrique (core/preview.py) : forme, echantillonnage, no-op sans rappel, jamais bloquant."""
from types import SimpleNamespace

import numpy as np

from core import preview


def _mesh(count: int):
    vertices = np.arange(count * 4 * 3, dtype=np.float64).reshape(-1, 3)
    return SimpleNamespace(tet_vertices=vertices, tetrahedra=np.arange(count * 4).reshape(-1, 4), tet_count=count)


def test_coords_shape_and_values():
    mesh = _mesh(2)
    coords = preview.preview_coords(mesh.tet_vertices, mesh.tetrahedra)
    assert coords.shape == (2, 4, 3) and coords.dtype == np.float32
    assert np.array_equal(coords[1, 0], mesh.tet_vertices[4].astype(np.float32))


def test_sampling_is_bounded_and_deterministic():
    mesh = _mesh(50)
    a = preview.preview_coords(mesh.tet_vertices, mesh.tetrahedra, limit=10)
    b = preview.preview_coords(mesh.tet_vertices, mesh.tetrahedra, limit=10)
    assert a.shape == (10, 4, 3) and np.array_equal(a, b)


def test_publish_calls_sink_then_noop():
    seen = []
    preview.set_tet_mesh_sink(lambda coords, total: seen.append((coords.shape, total)))
    try:
        preview.publish_tet_mesh(_mesh(3))
    finally:
        preview.set_tet_mesh_sink(None)
    preview.publish_tet_mesh(_mesh(3))
    assert seen == [((3, 4, 3), 3)]


def test_sink_error_never_raises():
    def boom(_coords, _total):
        raise OSError("disque plein")
    preview.set_tet_mesh_sink(boom)
    try:
        preview.publish_tet_mesh(_mesh(1))
    finally:
        preview.set_tet_mesh_sink(None)


def _field(tet_mesh):
    from core.mesh_types import ScalarField
    values = tet_mesh.tet_vertices[:, 2].astype(np.float64)       # distance au plateau z = 0
    gradient = np.tile([0.0, 0.0, 1.0], (len(tet_mesh.tetrahedra), 1))
    return ScalarField(values=values, gradient=gradient)


def test_field_samples():
    mesh = _mesh(3)
    samples, start = preview.field_samples(mesh, _field(mesh))
    assert samples.shape == (3, 7) and samples.dtype == np.float32
    centers = mesh.tet_vertices[mesh.tetrahedra].mean(axis=1)
    assert np.allclose(samples[:, :3], centers) and np.allclose(samples[:, 3], centers[:, 2])
    assert np.allclose(samples[:, 4:], [0, 0, 1])
    low = mesh.tet_vertices[mesh.tet_vertices[:, 2] <= mesh.tet_vertices[:, 2].min() + 1e-9]
    assert np.allclose(start, low.mean(axis=0))
    assert len(preview.field_samples(mesh, _field(mesh), limit=2)[0]) == 2


def test_publish_field_noop_and_safe():
    mesh = _mesh(2)
    preview.publish_field(mesh, _field(mesh))   # sans rappel : rien
    seen = []
    preview.set_field_sink(lambda samples, start: seen.append((samples.shape, len(start))))
    try:
        preview.publish_field(mesh, _field(mesh))
        assert seen == [((2, 7), 3)]
        preview.set_field_sink(lambda *_args: (_ for _ in ()).throw(OSError("plein")))
        preview.publish_field(mesh, _field(mesh))   # une erreur ne remonte jamais
    finally:
        preview.set_field_sink(None)
