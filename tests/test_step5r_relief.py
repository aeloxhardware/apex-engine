"""Relief facon Element Aeolis sur les couches de la chaleur (limite #103) : etapes 5r (`step5r_relief`), 6 (pose sur
la couche avec relief, `step6_on_layer`) et 6r (ecrasement et debit, `step6r_relief`)."""
import dataclasses
import os

import numpy as np
import pytest
import trimesh
from scipy.spatial import Delaunay

import main as M
from core import line_types, runtime
from core.mesh_types import Layer, ScalarField, TetMesh
from element_aeolis.relief import Relief
from element_ardor import step6_on_layer, step6r_relief
from element_ardor.step4_field_solver import FieldSolverParams
from element_ardor.step4_planar import PlanarParams
from element_ardor.step5r_relief import ReliefLayers, ReliefParams

H = 0.2
XS = np.arange(0.0, 10.01, 0.5)


def _relief(d: np.ndarray, g: float = 1.0, base_count=None) -> ReliefLayers:
    """Relief synthetique : plans de centres P_j = h/2 + j h, isovaleurs c_j = g P_j, delta `d` (K, ny, nx)."""
    k = len(d)
    planes = 0.5 * H + H * np.arange(k)
    iso = g * planes
    far = 1e3
    amp = np.abs(d)
    return ReliefLayers(iso=iso, planes=planes, relief=Relief(XS, XS, d, float(amp.max()), 0.0),
                        active=amp.reshape(k, -1).max(axis=1) > 1e-4, touched=amp.max(axis=0) > 1e-4,
                        w_iso=np.r_[iso[0] - far * g * H, iso, iso[-1] + far * g * H],
                        w_planes=np.r_[planes[0] - far * H, planes, planes[-1] + far * H], min_thickness=0.1,
                        base_count=k if base_count is None else base_count, w_top=float(planes[-1]) + 1.0)


def _crushed_right(k: int = 10, layer: int = 3) -> np.ndarray:
    """La couche `layer` descend d'une hauteur entiere sur x >= 5 : epaisseur nulle (ecrasee) a droite."""
    d = np.zeros((k, len(XS), len(XS)))
    d[layer][:, XS >= 5.0] = -H
    return d


def test_offset_is_delta_through_the_field_spacing():
    d = np.zeros((6, len(XS), len(XS)))
    d[2] = -0.05 * XS[None, :]                       # couche 2 inclinee le long de x
    rel = _relief(d, g=2.0)
    xy = np.array([[2.0, 3.0], [8.0, 3.0]])
    assert np.allclose(rel.offset(rel.iso[2], xy), 2.0 * -0.05 * xy[:, 0])
    assert np.allclose(rel.offset(rel.iso[1], xy), 0.0)
    assert rel.plane(float(rel.iso[4])) == 4 and rel.plane(float(rel.iso[4]) + 0.5 * H) is None
    assert rel.is_active(rel.iso[2]) and not rel.is_active(rel.iso[3])


def test_crushed_layer_gives_its_slice_to_the_next():
    rel = _relief(_crushed_right())
    xy = np.array([[2.0, 5.0], [8.0, 5.0]])
    assert np.allclose(rel.flow(np.array([3, 3]), xy), [1.0, 0.0])     # ecrasee a droite
    assert np.allclose(rel.flow(np.array([4, 4]), xy), [1.0, 2.0])     # la suivante reprend sa tranche
    assert np.allclose(rel.flow(np.array([6, 6]), xy), [1.0, 1.0])
    assert rel.min_ratio == pytest.approx(0.5)


def test_planes_above_the_field_only_when_the_relief_brings_them_down():
    d = np.zeros((8, len(XS), len(XS)))
    d[6][:, XS >= 5.0] = -3.0 * H                    # plan 6 (au-dessus du champ) redescend dans la piece
    d[7] = 0.5 * H                                   # plan 7 deplace mais reste au-dessus du sommet
    rel = dataclasses.replace(_relief(d, base_count=6), w_top=float(0.5 * H + 5 * H) + 0.05)
    out = rel.isovalues(rel.iso[:6])
    assert np.allclose(out, np.r_[rel.iso[:6], rel.iso[6]])


def _flat_layer(rel: ReliefLayers, j: int, polys: list, kinds: list) -> Layer:
    frame = (np.array([0.0, 0.0, float(rel.iso[j])]), np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0]))
    return Layer(id=j, contour_3d=[], region_ids=[0], local_frame=frame, isovalue=float(rel.iso[j]),
                 toolpath_2d=polys, toolpath_kinds=kinds, segment_colors=[None] * len(polys))


def test_crushed_points_are_cut_out_and_flow_is_carried():
    rel = _relief(_crushed_right())
    line = np.c_[np.linspace(1.0, 9.0, 17), np.full(17, 5.0), np.zeros(17)]
    wall = np.array([[0.5, 2.0, 0.0], [0.5, 8.0, 0.0]])
    layers = [_flat_layer(rel, 3, [line, wall], [line_types.INFILL, line_types.WALL_OUTER]),
              _flat_layer(rel, 4, [line.copy()], [line_types.INFILL])]
    out, report = step6r_relief.run(layers, rel, min_piece_length=0.4)
    crushed, above = out
    assert len(crushed.toolpath_2d) == len(crushed.toolpath_flow) == len(crushed.toolpath_kinds) == 2
    assert crushed.toolpath_kinds == [line_types.INFILL, line_types.WALL_OUTER]
    kept = crushed.toolpath_2d[0]
    assert kept[:, 0].max() == pytest.approx(4.75, abs=1e-6)           # coupe ou l'epaisseur relative vaut 1/2
    assert np.array_equal(crushed.toolpath_2d[1], wall)                # hors du relief : inchangee
    assert all(len(f) == len(p) for p, f in zip(crushed.toolpath_2d, crushed.toolpath_flow))
    flow = above.toolpath_flow[0]
    assert np.allclose(flow[above.toolpath_2d[0][:, 0] <= 4.5], 1.0)
    assert np.allclose(flow[above.toolpath_2d[0][:, 0] >= 5.0], 2.0)
    assert report.crushed > 0 and report.dropped_mm == pytest.approx(4.25, abs=1e-6)


def test_cut_ring_is_sewn_back_at_its_start():
    ring = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [1.0, 1.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 0.0]])
    pieces = step6r_relief._pieces(ring, np.array([1.0, 1.0, -1.0, 1.0, 1.0]), np.ones(5))
    assert len(pieces) == 1
    pts, flow = pieces[0]
    assert np.allclose(pts[:, :2], [[0.5, 1.0], [0.0, 1.0], [0.0, 0.0], [1.0, 0.0], [1.0, 0.5]])
    assert len(flow) == len(pts)


def _box(phi):
    g = np.stack(np.meshgrid(np.linspace(0, 10, 21), np.linspace(0, 10, 21), np.linspace(0, 5, 11), indexing="ij"),
                 axis=-1).reshape(-1, 3)
    tets = Delaunay(g).simplices
    return TetMesh(tet_vertices=g, tetrahedra=tets), ScalarField(values=phi(g), gradient=np.zeros((len(tets), 3)))


def test_on_layer_targets_the_layer_with_its_relief():
    d = np.zeros((20, len(XS), len(XS)))
    d[15] = -0.1 * XS[None, :]                       # couche 15 descend le long de x
    rel = _relief(d)
    tet_mesh, field = _box(lambda g: g[:, 2])        # phi = z
    infill = np.array([[1.0, 4.0, 0.0], [5.0, 4.0, 0.0], [9.0, 4.0, 0.0]])
    layer = Layer(id=0, contour_3d=[], region_ids=[0],
                  local_frame=(np.array([0.0, 0.0, 2.0]), np.array([1.0, 0.0, 0.0]), np.array([0.0, 1.0, 0.0])),
                  isovalue=float(rel.iso[15]), toolpath_2d=[infill], toolpath_kinds=[line_types.INFILL])
    out, report = step6_on_layer.run([layer], tet_mesh, field, step6_on_layer.OnLayerOptions(resample=False,
                                                                                              split_steps=False),
                                     relief=rel)
    z = 2.0 + out[0].toolpath_2d[0][:, 2]
    assert np.allclose(z, rel.iso[15] - 0.1 * infill[:, 0], atol=1e-6)
    assert report.unresolved == 0


def test_sloped_top_gets_a_parallel_skin(tmp_path):
    """Coin a dessus incline (14 deg), couches planes (sans couches conformes) : avec le relief, une couche couvre tout
    le dessus en le suivant ; des couches dessous sont ecrasees et la suivante reprend leur tranche."""
    pts = np.array([[0, 0, 0], [20, 0, 0], [20, 16, 0], [0, 16, 0], [0, 0, 4], [0, 16, 4], [20, 0, 9], [20, 16, 9]],
                   dtype=float)
    path = os.path.join(str(tmp_path), "coin.stl")
    trimesh.convex.convex_hull(pts).export(path)
    planar = dataclasses.replace(PlanarParams(), conform=None)
    p = M.PipelineParams(relief=ReliefParams(reach=6.0), field_solver=FieldSolverParams(planar=planar))
    with runtime.use(p.runtime):
        stage = lambda *_a, **_k: None                                       # noqa: E731
        md, tm, rep = M._ingest_stage(path, p, None, None, stage, [None])
        om, graph, field = M._analysis_stages(p, md, tm, rep, stage)
        layers, relief = M._layers_stage(p, tm, md, field, graph)
        out, skin = M._toolpath2d_stage(p, tm, field, layers, md, om, relief)
    assert relief is not None and skin is None
    slopes = []
    for layer in out:
        if not layer.toolpath_2d:
            continue
        o, u, v = (np.asarray(a, dtype=float) for a in layer.local_frame)
        n = np.cross(u, v)
        q = np.concatenate([np.asarray(t, dtype=float) for t in layer.toolpath_2d])
        xyz = o + q[:, :1] * u + q[:, 1:2] * v + q[:, 2:3] * n / np.linalg.norm(n)
        if np.ptp(xyz[:, 0]) > 16.0:
            slopes.append(np.polyfit(xyz[:, 0], xyz[:, 2], 1)[0])
    assert any(abs(s - 0.25) < 0.05 for s in slopes)                  # au moins une couche parallele au dessus
    flows = np.concatenate([f for layer in out if layer.toolpath_flow for f in layer.toolpath_flow if f is not None])
    assert (np.abs(flows - 1.0) > 0.05).any() and (flows > 0).all()


def test_crushed_zone_is_cut_from_the_contour_before_step6():
    """La zone ecrasee est retiree du contour AVANT l'etape 6 (comme chez Aeolis) : parois et remplissage sont generes
    autour de la partie imprimee, au lieu de bouts coupes apres coup."""
    rel = _relief(_crushed_right())
    assert rel.crushed_nodes()[3][:, XS >= 5.0].all() and not rel.crushed_nodes()[3][:, XS < 4.5].any()
    square = np.array([[1, 1, 0], [9, 1, 0], [9, 9, 0], [1, 9, 0], [1, 1, 0]], float)
    layer = dataclasses.replace(_flat_layer(rel, 3, [], []), contour_3d=[square + [0, 0, rel.iso[3]]],
                                toolpath_2d=None, toolpath_kinds=None, segment_colors=None)
    (out,), count = step6r_relief.crop([layer], rel, 0.4)
    assert count == 1
    (loop,) = out.contour_3d
    assert 4.5 <= loop[:, 0].max() < 5.0 and loop[:, 0].min() == pytest.approx(1.0)   # bord interpole, sans escalier
    assert np.allclose(loop[:, 2], rel.iso[3])
    untouched = dataclasses.replace(layer, isovalue=float(rel.iso[5]))
    assert step6r_relief.crop([untouched], rel, 0.4)[1] == 0
    # ce qui reste contre la zone, plus etroit qu'un cordon, part avec elle (aucun cordon n'y tient)
    strip = np.array([[4.7, 1, 0], [9, 1, 0], [9, 9, 0], [4.7, 9, 0], [4.7, 1, 0]], float)
    sliver = dataclasses.replace(layer, contour_3d=[strip + [0, 0, rel.iso[3]]])
    assert step6r_relief.crop([sliver], rel, 0.4)[0][0].contour_3d == []
