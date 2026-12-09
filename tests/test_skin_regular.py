"""Regularite du lissage non planaire (limite #100) : retrait des cordons du corps, lignes droites sur une zone plane,
cordons de bande arretes aux coupures, rattachement des ilots de bande."""
import numpy as np

from core.mesh_types import ScalarField, TetMesh
from element_ardor.skin import carve, zones
from element_ardor.skin import surface_paths as sp
from element_ardor.skin import surface_patterns as pat


def _grid(nx, ny, step):
    """Plan z = 0 maille en triangles, nx x ny sommets espaces de `step`."""
    xs, ys = np.arange(nx) * step, np.arange(ny) * step
    gx, gy = np.meshgrid(xs, ys, indexing="ij")
    v = np.column_stack([gx.ravel(), gy.ravel(), np.zeros(gx.size)])
    f = []
    for i in range(nx - 1):
        for j in range(ny - 1):
            a, b, c, d = i * ny + j, (i + 1) * ny + j, (i + 1) * ny + j + 1, i * ny + j + 1
            f += [[a, b, c], [a, c, d]]
    return v, np.array(f)


def _one_tet_field(grad):
    tm = TetMesh(tet_vertices=np.array([[0, 0, -1.0], [9, 0, -1.0], [0, 9, -1.0], [0, 0, 8.0]]),
                 tetrahedra=np.array([[0, 1, 2, 3]]))
    values = tm.tet_vertices @ np.asarray(grad, float)
    return tm, ScalarField(values=values, gradient=np.array([grad], float))


def test_retrait_des_cordons_du_corps_selon_l_angle():
    v, f = _grid(3, 3, 1.0)
    iso = np.arange(0.0, 10.0, 0.2)
    tm, field = _one_tet_field([0.0, 0.0, 1.0])           # couches paralleles a la face : h/2 entier
    assert np.allclose(carve.body_margin(v, f, tm, field, iso), 0.1)
    tm, field = _one_tet_field([1.0, 0.0, 0.0])           # couches perpendiculaires : rien en plus
    assert np.allclose(carve.body_margin(v, f, tm, field, iso), 0.0, atol=1e-12)


def test_zone_plane_lignes_droites_a_l_ecart_exact():
    v, f = _grid(31, 31, 0.5)                              # 15 x 15 mm
    zm = sp.ZoneMesh(v, f)
    d_edge = zm.distance_to_boundary()
    lines = pat.parallel_lines(zm, 0.4, 0.05, 45.0, False, d_edge)
    assert len(lines) > 30
    m = np.array([-1.0, 1.0, 0.0]) / np.sqrt(2.0)           # normale aux lignes a 45 deg
    offsets = []
    for _k, pl in lines:
        d = pl.points @ m
        assert np.ptp(d) < 1e-6                             # droite
        offsets.append(d.mean())
    gaps = np.diff(np.unique(np.round(offsets, 6)))
    assert np.allclose(gaps, 0.4, atol=1e-6)                 # ecart exact, aucune derive


def test_bande_cordons_arretes_a_la_coupure():
    v, f = _grid(41, 5, 0.4)                                # bande 16 x 1,6 mm
    left = np.flatnonzero(v[f].mean(axis=1)[:, 0] < 8.0)
    zm = sp.ZoneMesh(v, f[left])
    cut = np.array([[[8.0, 0.0, 0.0], [8.0, 1.6, 0.0]]])
    res = pat.strip_lines(zm, 0.4, 0.05, cut_segments=cut)
    assert res.paths
    for p in res.paths:                                     # U autour du vrai bout (x = 0), ouvert sur la coupure
        assert np.linalg.norm(p[0] - p[-1]) > 0.3          # jamais une boucle fermee
        assert np.isclose(p[0, 0], 8.0, atol=0.05) and np.isclose(p[-1, 0], 8.0, atol=0.05)
    closed = pat.concentric_conform(zm, 0.4, 0.05)
    assert any(np.linalg.norm(p[0] - p[-1]) < 1e-6 for p in closed.paths)   # sans coupure : anneaux fermes


def test_ilot_de_bande_rattache_sauf_face_re_calee():
    v, f = _grid(11, 11, 1.0)                               # 10 x 10 mm, 200 faces
    c = v[f].mean(axis=1)
    island = (np.abs(c[:, 0] - 5) < 1) & (np.abs(c[:, 1] - 5) < 1)
    band = np.where(island, 0, 1)
    piece = np.zeros(len(f), int)
    moment = np.full(len(f), 3)
    areas = np.full(len(f), 0.5)
    band_moments = {0: np.array([4, 9])}
    out = zones._absorb_islands(f, areas, np.ones(len(f), bool), piece, band.copy(), moment, band_moments, 15.0)
    assert (out == 1).all()                                  # ilot de 4 mm2 rattache a la bande voisine
    pinned = island.copy()
    out = zones._absorb_islands(f, areas, ~pinned, piece, band.copy(), moment, band_moments, 15.0)
    assert (out[island] == 0).all()                          # re-cale par P5 : laisse dans sa bande
    high = np.where(island, 10, 3)                           # la matiere dessous n'est pas la au moment 9
    out = zones._absorb_islands(f, areas, np.ones(len(f), bool), piece, band.copy(), high, band_moments, 15.0)
    assert (out[island] == 0).all()


def test_lignes_en_phase_jusqu_aux_coutures_sans_cordon_de_bord():
    """Zone d'une surface decoupee (collier du toit autour de la cheminee d'un Benchy) : la distance au bord ne compte
    que les VRAIS bords ; a la couture, elle reste grande (ni cordon de bord ni rognage, les lignes vont jusqu'a la
    couture). Zone toute bordee de coutures : aucun bord."""
    from element_ardor.skin import paths
    v, f = _grid(21, 21, 0.5)                               # 10 x 10 mm
    left = np.flatnonzero(v[f].mean(axis=1)[:, 0] < 5.0)
    zm = sp.ZoneMesh(v, f[left])
    cut = np.array([[[5.0, 0.0, 0.0], [5.0, 10.0, 0.0]]])
    d = paths._real_edge_distance(zm, cut, zm.distance_to_boundary())
    on_cut = np.isclose(zm.V[:, 0], 5.0) & (zm.V[:, 1] > 3.0) & (zm.V[:, 1] < 7.0)
    assert d[on_cut].min() > 2.9                            # couture : loin de tout vrai bord
    assert np.allclose(d[np.isclose(zm.V[:, 0], 0.0)], 0.0, atol=1e-6)
    sides = np.array([[[0, 0, 0], [5, 0, 0]], [[5, 0, 0], [5, 10, 0]], [[5, 10, 0], [0, 10, 0]], [[0, 10, 0], [0, 0, 0]]],
                     float)
    assert np.all(paths._real_edge_distance(zm, sides, zm.distance_to_boundary()) >= 100.0)
