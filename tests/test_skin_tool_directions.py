"""Axe de la tete des passes de lissage (`zones.tool_directions`, limite #99) et cache des rayons des micro-zones."""
import numpy as np

from element_ardor.skin import surface_paths
from element_ardor.skin.zones import tool_directions


def _normal(tilt_deg, azimuth_deg=0.0):
    t, a = np.radians(tilt_deg), np.radians(azimuth_deg)
    return np.array([np.sin(t) * np.cos(a), np.sin(t) * np.sin(a), np.cos(t)])


def test_verticale_sous_l_angle_de_contact():
    d = tool_directions(np.array([_normal(0.0), _normal(30.0), _normal(59.0, 120.0)]), 60.0)
    assert np.allclose(d, [0.0, 0.0, 1.0])


def test_penche_seulement_de_l_excedent_vers_la_normale():
    n = _normal(80.0, 45.0)
    d = tool_directions(n[None, :], 60.0)[0]
    assert np.isclose(np.linalg.norm(d), 1.0)
    assert np.isclose(np.degrees(np.arccos(d[2])), 20.0)                     # 80 - 60
    assert np.isclose(np.degrees(np.arccos(np.clip(d @ n, -1, 1))), 60.0)    # reste a 60 deg de la normale
    assert np.isclose(np.arctan2(d[1], d[0]), np.radians(45.0))              # meme azimut que la normale


def test_sans_angle_de_contact_la_normale():
    n = np.array([_normal(70.0, 10.0), _normal(10.0)])
    assert np.array_equal(tool_directions(n, None), n)


def _strip(width, length=6.0, step=0.1):
    """Bande plane width x length maillee en triangles (z = 0)."""
    xs, ys = np.arange(0.0, length + 1e-9, step), np.arange(0.0, width + 1e-9, step)
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    v = np.column_stack([gx.ravel(), gy.ravel(), np.zeros(gx.size)])
    nx, ny = len(xs), len(ys)
    f = []
    for i in range(nx - 1):
        for j in range(ny - 1):
            a, b, c, d = i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1
            f += [[a, b, c], [a, c, d]]
    return v, np.array(f)


def test_cache_des_rayons_meme_resultat():
    v, f = _strip(0.6)
    zone = np.zeros(len(f), dtype=int)
    args = (v, f, np.full(len(f), 0.005), zone, np.array([0]), np.full(len(f), 10), 0.6)
    cache = {}
    first = surface_paths.merge_micro_zones(*args, cache)
    assert len(cache) == 1
    second = surface_paths.merge_micro_zones(*args, cache)
    assert first[3] == second[3] == {0: "isolee"}           # bande de 0,6 mm : micro-zone, isolee
    assert np.array_equal(first[0], second[0])
