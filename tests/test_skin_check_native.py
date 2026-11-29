"""Controle de collision du lissage natif (`apex_core.SkinCheckIndex`, cpp/src/core/skin_check.cpp).

Deux garanties (R-030 point 6 : pas de correctif natif sans test d'equivalence) :
  1. `check_zone_parallel` (qui saute les groupes de points de la tete hors de portee) rend EXACTEMENT, au bit, ce que rend
     `check_zone` (la version serie, inchangee, qui teste tous les points de la tete) ;
  2. les deux rendent ce qu'un calcul NumPy independant (force brute) rend, sur une scene sans couche temporaire
     ambigue (lignes d'un seul point : les obstacles d'un point teste sont ceux des lignes PRECEDENTES).
"""
import numpy as np
import pytest

from core import _cpp

pytestmark = pytest.mark.skipif(not _cpp.available(), reason="noyau natif non construit")

REACH = 2.0
CELL = REACH + 1.0
MARGIN = 0.5
PLATE_RADIUS = 150.0
STEP = 0.7


def _index(perm_lines, step=STEP):
    index = _cpp.module().SkinCheckIndex(CELL)
    pts, starts = _flat(perm_lines)
    index.add_polylines(pts, starts, step)
    return index


def _flat(lines):
    pts = np.ascontiguousarray(np.vstack(lines), dtype=float)
    starts = np.r_[0, np.cumsum([len(line) for line in lines])].astype(np.int64)
    return pts, starts


def _walk(rng, n, origin, scale=0.8):
    return np.asarray(origin, dtype=float) + np.cumsum(rng.normal(0.0, scale, (n, 3)), axis=0)


def _head(rng, n=2500):
    """Pointe pres de l'origine, corps loin au-dessus : la plupart des points sont loin de la piece (cas ou l'on saute)."""
    tip = rng.normal(0.0, 1.5, (n // 5, 3))
    body = np.column_stack([rng.normal(0.0, 6.0, n - n // 5), rng.normal(0.0, 6.0, n - n // 5),
                            rng.uniform(4.0, 90.0, n - n // 5)])
    return np.ascontiguousarray(np.vstack([tip, body]), dtype=float)


AXES = np.array([[1.0, 0.0, 0.0], [0.0, 1.0, 0.0]])


def _angles(rng, n):
    a = rng.uniform(-1.0, 1.0, (n, 2))
    return np.ascontiguousarray(np.cos(a)), np.ascontiguousarray(np.sin(a))


def _scene(seed, n_zone_lines=4, line_len=40):
    rng = np.random.default_rng(seed)
    perm = [_walk(rng, 60, rng.uniform(-8, 8, 3) + [0, 0, 6]) for _ in range(6)]
    zone = [_walk(rng, line_len, rng.uniform(-6, 6, 3) + [0, 0, 8]) for _ in range(n_zone_lines)]
    zone.append(_walk(rng, 10, [200.0, 200.0, 50.0]))      # une ligne loin de tout : aucun contact, tout est elimine
    return rng, perm, zone


def _run(index, head, zone, cos, sin, tested, parallel, threads=0):
    pts, starts = _flat(zone)
    args = (head, AXES, pts, starts, cos, sin, np.asarray(tested, dtype=np.int64), PLATE_RADIUS, MARGIN, REACH, STEP)
    if parallel:
        return index.check_zone_parallel(*args, threads)
    return index.check_zone(*args)


@pytest.mark.parametrize("seed", [1, 2, 3, 4])
@pytest.mark.parametrize("stride", [1, 3])
def test_parallel_with_culling_is_bit_identical_to_serial(seed, stride):
    rng, perm, zone = _scene(seed)
    head = _head(rng)
    n_points = sum(len(line) for line in zone)
    cos, sin = _angles(rng, n_points)
    tested = np.arange(0, n_points, stride)
    index = _index(perm)
    plate_s, dist_s = _run(index, head, zone, cos, sin, tested, parallel=False)
    for threads in (1, 4, 0):
        plate_p, dist_p = _run(index, head, zone, cos, sin, tested, parallel=True, threads=threads)
        assert np.array_equal(plate_s, plate_p), f"plateau different (graine {seed}, fils {threads})"
        assert np.array_equal(dist_s, dist_p), f"distance differente (graine {seed}, fils {threads})"


def test_scene_exercises_both_culled_and_tested_groups():
    """La scene n'est pas triviale : certains points ont un contact, d'autres aucun (sinon le test ne prouve rien)."""
    rng, perm, zone = _scene(7)
    head = _head(rng)
    n_points = sum(len(line) for line in zone)
    cos, sin = _angles(rng, n_points)
    _plate, dist = _run(_index(perm), head, zone, cos, sin, np.arange(n_points), parallel=True)
    assert np.isfinite(dist).any(), "aucun point proche d'un obstacle"
    assert np.isinf(dist).any(), "tous les points ont un obstacle a portee : rien n'est elimine"


def _rodrigues(vertices, cos_row, sin_row):
    v = vertices.copy()
    for ax in reversed(range(len(AXES))):
        k, c, s = AXES[ax], cos_row[ax], sin_row[ax]
        dot = v @ k
        v = v * c + np.cross(k, v) * s + np.outer(dot, k) * (1.0 - c)
    return v


def _brute_force(perm, zone_points, head, cos, sin, tested):
    """Distance et plateau d'apres la definition : obstacles = sommets des lignes permanentes + lignes d'un point precedentes."""
    perm_pts = np.vstack(perm)
    bound = REACH + 1.0
    plates, dists = [], []
    for i in tested:
        obstacles = np.vstack([perm_pts, zone_points[:i]]) if i > 0 else perm_pts
        placed = _rodrigues(head, cos[i], sin[i]) + zone_points[i]
        plate = bool(np.any((placed[:, 2] < MARGIN) & (np.hypot(placed[:, 0], placed[:, 1]) < PLATE_RADIUS + MARGIN)))
        nearest = np.min(np.linalg.norm(placed[:, None, :] - obstacles[None, :, :], axis=2))
        plates.append(plate)
        dists.append(nearest if nearest < bound else np.inf)
    return np.array(plates), np.array(dists)


@pytest.mark.parametrize("seed", [11, 12])
def test_matches_independent_brute_force(seed):
    rng = np.random.default_rng(seed)
    perm = [_walk(rng, 40, rng.uniform(-8, 8, 3) + [0, 0, 6]) for _ in range(4)]
    zone_points = np.vstack([_walk(rng, 1, rng.uniform(-6, 6, 3) + [0, 0, 8])[0] for _ in range(25)])
    zone = [zone_points[k:k + 1] for k in range(len(zone_points))]
    head = _head(rng, n=400)
    cos, sin = _angles(rng, len(zone_points))
    tested = np.arange(len(zone_points))
    # pas de densification (seuls les sommets comptent) : le pas est tres grand
    index = _index(perm, step=1e9)
    pts, starts = _flat(zone)
    expected_plate, expected_dist = _brute_force(perm, zone_points, head, cos, sin, tested)
    for parallel in (False, True):
        args = (head, AXES, pts, starts, cos, sin, tested.astype(np.int64), PLATE_RADIUS, MARGIN, REACH, 1e9)
        plate, dist = index.check_zone_parallel(*args, 0) if parallel else index.check_zone(*args)
        assert np.array_equal(plate, expected_plate)
        assert np.array_equal(np.isinf(dist), np.isinf(expected_dist))
        finite = np.isfinite(expected_dist)
        assert np.allclose(dist[finite], expected_dist[finite], rtol=0, atol=1e-9)


def test_plate_contact_is_found_when_the_head_dips_below_the_margin():
    """Un point de la tete sous `margin` dans le rayon du plateau : contact, meme si aucun obstacle n'est a portee."""
    head = np.array([[0.0, 0.0, -3.0], [0.0, 0.0, 40.0], [0.0, 0.0, 41.0]])
    perm = [np.array([[100.0, 100.0, 100.0], [101.0, 100.0, 100.0]])]       # tres loin
    zone = [np.array([[0.0, 0.0, 1.0]])]                                      # pointe a z = -2 < margin
    cos, sin = np.ones((1, 2)), np.zeros((1, 2))
    index = _index(perm)
    for parallel in (False, True):
        plate, dist = _run(index, head, zone, cos, sin, [0], parallel=parallel)
        assert bool(plate[0]) is True
        assert np.isinf(dist[0])
