"""Remaillage plan isotrope des zones de lissage (`element_ardor/skin/surface_mesh.planar_remesh`, limite #103) :
triangles-aiguilles remplaces par des triangles reguliers sur la meme surface ; une zone qui se replie est refusee."""
import numpy as np

from element_ardor.skin import surface_mesh as SM


def _fan(n=200, size=10.0, tilt=0.15):
    """Carre en eventail d'aiguilles (sommet en un coin), legerement incline : comme le toit d'un Benchy."""
    t = np.linspace(0.0, 1.0, n + 1)
    edge = np.concatenate([np.c_[np.full(n + 1, size), t * size], np.c_[(1 - t[1:]) * size, np.full(n, size)]])
    v2 = np.vstack([[0.0, 0.0], edge])
    v = np.c_[v2, tilt * v2[:, 0]]
    f = np.array([[0, i, i + 1] for i in range(1, len(v2) - 1)])
    return v, f


def _quality(v, f):
    tri = v[f]
    area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    e2 = (np.linalg.norm(tri - np.roll(tri, 1, axis=1), axis=2) ** 2).sum(axis=1)
    return 4 * np.sqrt(3) * area / e2, area.sum()


def test_needle_fan_is_remeshed_into_regular_triangles_on_the_same_surface():
    v, f = _fan()
    q0, a0 = _quality(v, f)
    out = SM.planar_remesh(v, f, 0.4)
    assert out is not None
    v2, f2, parent = out
    q1, a1 = _quality(v2, f2)
    assert np.median(q0) < 0.1 and np.median(q1) > 0.8
    assert abs(a1 - a0) < 0.01 * a0
    assert np.allclose(v2[:, 2], 0.15 * v2[:, 0], atol=1e-9)        # points reportes sur la surface d'origine
    assert len(parent) == len(f2) and parent.min() >= 0 and parent.max() < len(f)
    assert len(SM.boundary_loops(f2)) == 1


def test_folded_zone_is_refused():
    """Deux nappes au-dessus du meme point (bande repliee) : une seule serait gardee, la zone est refusee."""
    v = np.array([[0, 0, 0], [4, 0, 0], [4, 2, 0], [0, 2, 0], [4, 0, 1], [4, 2, 1], [1, 0, 1], [1, 2, 1]], float)
    f = np.array([[0, 1, 2], [0, 2, 3], [1, 4, 5], [1, 5, 2], [4, 6, 7], [4, 7, 5]])
    assert SM.planar_remesh(v, f, 0.2) is None
