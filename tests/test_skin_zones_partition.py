"""Partition de la peau : les index groupes (2026-12-09, partition 12 -> 3 s par tour) rendent ce que rendaient les
masques sur toute la surface."""
import numpy as np
import trimesh

from element_ardor.skin import surface_paths as sp
from element_ardor.skin import zones


def _sphere():
    m = trimesh.creation.icosphere(3, radius=10.0)
    return np.asarray(m.vertices), np.asarray(m.faces)


def test_faces_proches_comme_la_distance_exacte():
    v, f = _sphere()
    centers = v[f].mean(axis=1)
    rng = np.random.default_rng(3)
    d = rng.normal(size=(7, 3))
    pts = d / np.linalg.norm(d, axis=1, keepdims=True) * rng.uniform(8.5, 11.5, size=(7, 1))   # pres de la sphere
    within = zones._FacesWithin(v, f, centers, 2.0)
    d_vertex = np.linalg.norm(v[f][:, :, None, :] - pts[None, None], axis=3).min(axis=(1, 2))
    d_centre = np.linalg.norm(centers[:, None] - pts[None], axis=2).min(axis=1)
    expected = np.minimum(d_vertex, d_centre) <= 2.0
    assert expected.any() and not expected.all()
    assert np.array_equal(within(pts), expected)


def test_faces_et_paires_par_zone_comme_les_masques():
    v, f = _sphere()
    zone = np.digitize(v[f].mean(axis=1)[:, 2], [-6.0, -1.0, 4.0]) - 1      # -1 = hors zone
    members = sp._members(zone, 3)
    for z in range(3):
        assert np.array_equal(members[z], np.flatnonzero(zone == z))
    pa, pb = np.array([0, 1, 5, 9]), np.array([1, 2, 9, 3])
    pairs_of = sp._pairs_of_faces(pa, pb, len(f))
    ids = np.array([1, 9])
    assert np.array_equal(pairs_of(ids), np.flatnonzero(np.isin(pa, ids) | np.isin(pb, ids)))
    comp = np.array([0, 0, 1, 1, 2])
    groups = zones._group_by(comp, 3)
    assert [g.tolist() for g in groups] == [[0, 1], [2, 3], [4]]
