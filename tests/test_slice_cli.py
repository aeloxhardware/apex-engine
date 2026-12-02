"""
Protocole d'appel du tranchage (slice_cli, RULES du depot apex §5 ; contrats C2 et C3).
"""
import json
import os
import re
import types

import pytest
import trimesh

import slice_cli
from config import schema


def _request(tmp_path, **overrides):
    data = {"contract": schema.APEX_CONTRACT_VERSION, "mesh": "m.stl", "output_dir": str(tmp_path)}
    data.update(overrides)
    return json.dumps(data)


def test_steps_are_unique_and_end_with_export():
    steps = slice_cli._steps()
    slugs = [s["slug"] for s in steps]
    assert len(slugs) == len(set(slugs)) and slugs[-1] == "export"
    assert all(s["label"] for s in steps)


def test_steps_command_prints_contract_and_steps(capsys):
    assert slice_cli.steps_main([]) == 0
    out = json.loads(capsys.readouterr().out)
    assert out["contract"] == schema.APEX_CONTRACT_VERSION and out["steps"] == slice_cli._steps()


def test_schema_carries_the_contract_number():
    from scripts import gen_params
    assert json.loads(gen_params.build_schema())["x-apex-contract"] == schema.APEX_CONTRACT_VERSION


@pytest.mark.parametrize("text, fragment", [
    ("pas du json", "illisible"),
    ("[]", "objet JSON"),
    (json.dumps({"contract": schema.APEX_CONTRACT_VERSION, "mesh": "m", "output_dir": "o", "extra": 1}),
     "inconnu"),
    (json.dumps({"mesh": "m", "output_dir": "o"}), "obligatoire"),
    (json.dumps({"contract": schema.APEX_CONTRACT_VERSION + 1, "mesh": "m", "output_dir": "o"}), "contrat"),
    (json.dumps({"contract": True, "mesh": "m", "output_dir": "o"}), "contrat"),
    (json.dumps({"contract": schema.APEX_CONTRACT_VERSION, "mesh": "m", "output_dir": "o",
                 "output_name": "dossier/x.gcode"}), "output_name"),
    (json.dumps({"contract": schema.APEX_CONTRACT_VERSION, "mesh": "m", "output_dir": "o",
                 "params": {"resolutoin": 1.0}}), "resolutoin"),
    (json.dumps({"contract": schema.APEX_CONTRACT_VERSION, "mesh": "m", "output_dir": "o",
                 "gcode_params": {"nope": 1}}), "nope"),
])
def test_invalid_requests_are_refused(text, fragment):
    with pytest.raises(slice_cli.InvalidRequest, match=fragment):
        slice_cli.parse_request(text)


def test_partial_params_keep_defaults_and_gcode_is_strict_by_default(tmp_path):
    from main import PipelineParams
    req = slice_cli.parse_request(_request(tmp_path, params={"resolution": 2.5}, gcode_params={"print_speed": 20}))
    assert req["params"].resolution == 2.5
    assert req["params"].layers.layer_height_base == PipelineParams().layers.layer_height_base
    assert req["gcode_params"].print_speed == 20 and req["gcode_params"].strict is True


@pytest.mark.parametrize("tip_below, depth, turns, limit, expected", [
    (1, -0.05, 3.0, None, "pour 1 mouvement (jusqu'à 0,05 mm"),
    (4, -0.17, 3.0, None, "pour 4 mouvements (jusqu'à 0,17 mm"),
    (0, 1.0, 12.5, 10.0, "(12,5 tours) dépasse la limite (10,0 tours)"),
])
def test_export_refusal_message_agrees_in_number(tip_below, depth, turns, limit, expected):
    report = types.SimpleNamespace(tip_below_plate=tip_below, tip_z_min=depth, y_turns=turns)
    message = slice_cli.export_refusal_message(report, types.SimpleNamespace(max_y_turns=limit))
    assert expected in message
    assert "1 mouvements" not in message


def _box_stl(tmp_path):
    path = tmp_path / "cube.stl"
    trimesh.creation.box(extents=(8, 8, 8)).export(path)
    return str(path)


def _events(stderr: str):
    out = []
    for line in stderr.splitlines():
        try:
            event = json.loads(line)
        except json.JSONDecodeError:
            continue   # journal libre du pipeline
        if isinstance(event, dict) and event.get("type") in ("step", "log", "tet_mesh", "field"):
            out.append(event)
    return out


def test_slice_end_to_end(tmp_path, capsys):
    request = tmp_path / "req.json"
    out_dir = tmp_path / "sortie"
    request.write_text(_request(tmp_path, mesh=_box_stl(tmp_path), output_dir=str(out_dir),
                                params={"resolution": 3.0}))
    assert slice_cli.slice_main(["--request", str(request)]) == 0
    captured = capsys.readouterr()

    # sortie standard : une seule ligne, le resultat
    lines = captured.out.strip().splitlines()
    assert len(lines) == 1
    result = json.loads(lines[0])
    assert result["status"] == "ok" and result["contract"] == schema.APEX_CONTRACT_VERSION
    assert os.path.isfile(result["gcode"]) and result["report"]["moves"] > 0
    assert result["toolpath_points"] > 0 and "placement_offset_z" in result

    # progression : chaque etape annoncee, dans l'ordre, de 0 a 1, et seulement celles-la
    steps = [e for e in _events(captured.err) if e["type"] == "step"]
    expected = [s["slug"] for s in slice_cli._steps()]
    assert [e["slug"] for e in steps if e["fraction"] == 0.0] == expected
    assert [e["slug"] for e in steps if e["fraction"] == 1.0] == expected
    assert all(0.0 <= e["fraction"] <= 1.0 for e in steps)

    # R-017 : fractions intermediaires reelles, croissantes dans chaque etape (jamais un recul)
    for slug in expected:
        fractions = [e["fraction"] for e in steps if e["slug"] == slug]
        assert fractions == sorted(fractions), slug
    intermediate = {e["slug"] for e in steps if 0.0 < e["fraction"] < 1.0}
    assert {"import", "tetrahedralization", "field", "machine_toolpath", "export"} <= intermediate
    # R-022 : « import » est fini (1.0) avant que « tetrahedralization » commence (0.0)
    order = [(e["slug"], e["fraction"]) for e in steps if e["slug"] in ("import", "tetrahedralization")]
    assert order.index(("import", 1.0)) < order.index(("tetrahedralization", 0.0))
    assert "ingest" not in [s["slug"] for s in slice_cli._steps()]

    # apercu du maillage : duree mesuree de la tetraedralisation et mailleur employe
    tet = [e for e in _events(captured.err) if e["type"] == "tet_mesh"]
    assert len(tet) == 1 and tet[0]["seconds"] >= 0 and tet[0]["mesher"] == "tetgen"
    field = [e for e in _events(captured.err) if e["type"] == "field"]
    assert len(field) == 1 and field[0]["samples"] > 0 and len(field[0]["start"]) == 3

    # aucun fichier temporaire ne reste (apercus compris)
    assert sorted(os.listdir(out_dir)) == [os.path.basename(result["gcode"])]


def test_slice_missing_mesh_is_invalid_request(tmp_path, capsys):
    request = tmp_path / "req.json"
    request.write_text(_request(tmp_path, mesh=str(tmp_path / "absent.stl")))
    assert slice_cli.slice_main(["--request", str(request)]) == 2
    captured = capsys.readouterr()
    assert json.loads(captured.out.strip().splitlines()[-1])["status"] == "invalid_request"
    assert any(e["type"] == "log" and e["level"] == "error" for e in _events(captured.err))


def test_slice_unreadable_model_is_refused_with_exit_3(tmp_path, capsys):
    bad = tmp_path / "vide.stl"
    bad.write_text("ceci n'est pas un maillage")
    request = tmp_path / "req.json"
    request.write_text(_request(tmp_path, mesh=str(bad)))
    assert slice_cli.slice_main(["--request", str(request)]) == 3
    result = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert result["status"] in ("model_refused", "surface_inconsistent") and result["message"]
    assert re.fullmatch(r"[A-Z]{3}\.[A-Z]\.[0-9]\.[0-9]", result["error_code"])   # docs/erreurs/ : code de l'erreur
    assert not [f for f in os.listdir(tmp_path) if f.endswith((".gcode", ".part"))]


def test_steps_command_lists_aeolis_steps(capsys):
    assert slice_cli.steps_main(["--algorithm", "element-aeolis"]) == 0
    out = json.loads(capsys.readouterr().out)
    slugs = [s["slug"] for s in out["steps"]]
    assert out["algorithm"] == "element-aeolis"
    assert slugs == ["import", "heightfield", "layer_surfaces", "toolpath2d", "collision", "export"]
    assert len(slugs) == len(set(slugs)) and all(s["label"] for s in out["steps"])


def test_steps_command_rejects_unknown_algorithm():
    with pytest.raises(SystemExit):
        slice_cli.steps_main(["--algorithm", "inconnu"])


# -- Element Aeolis par le meme protocole (R-024) ---------------------------------------------------
def _plate_stl(tmp_path):
    path = tmp_path / "plaque.stl"
    trimesh.creation.box(extents=(12, 12, 3)).export(path)
    return str(path)


def test_default_algorithm_is_ardor(tmp_path):
    req = slice_cli.parse_request(_request(tmp_path))
    assert req["algorithm"] == "element-ardor"


def test_aeolis_request_uses_its_own_params(tmp_path):
    req = slice_cli.parse_request(_request(tmp_path, algorithm="element-aeolis",
                                           params={"min_layer_height": 0.08, "toolpath": {"wall_count": 3}}))
    assert req["algorithm"] == "element-aeolis" and req["gcode_params"] is None
    assert req["params"].min_layer_height == 0.08 and req["params"].toolpath.wall_count == 3
    assert req["params"].max_layer_height == 0.25


@pytest.mark.parametrize("overrides, fragment", [
    ({"algorithm": "inconnu"}, "algorithm"),
    ({"algorithm": "element-aeolis", "gcode_params": {"print_speed": 20}}, "gcode_params"),
    ({"algorithm": "element-aeolis", "params": {"resolution": 1.0}}, "resolution"),
])
def test_invalid_algorithm_requests_are_refused(tmp_path, overrides, fragment):
    with pytest.raises(slice_cli.InvalidRequest, match=fragment):
        slice_cli.parse_request(_request(tmp_path, **overrides))


def test_slice_aeolis_end_to_end(tmp_path, capsys):
    request = tmp_path / "req.json"
    out_dir = tmp_path / "sortie"
    request.write_text(_request(tmp_path, mesh=_plate_stl(tmp_path), output_dir=str(out_dir),
                                algorithm="element-aeolis"))
    assert slice_cli.slice_main(["--request", str(request)]) == 0
    captured = capsys.readouterr()
    lines = captured.out.strip().splitlines()
    assert len(lines) == 1
    result = json.loads(lines[0])
    assert result["status"] == "ok" and result["algorithm"] == "element-aeolis"
    assert os.path.isfile(result["gcode"]) and result["layers"] > 0 and result["warnings"] == []
    assert open(result["gcode"], encoding="utf-8").readline().startswith("; ")
    steps = [e for e in _events(captured.err) if e["type"] == "step"]
    expected = [s["slug"] for s in slice_cli._steps("element-aeolis")]
    assert [e["slug"] for e in steps if e["fraction"] == 0.0] == expected
    assert [e["slug"] for e in steps if e["fraction"] == 1.0] == expected
    assert {e["slug"] for e in steps} == set(expected)
    assert sorted(os.listdir(out_dir)) == [os.path.basename(result["gcode"])]


def _standing_torus(tmp_path):
    path = tmp_path / "tore.stl"
    ring = trimesh.creation.torus(major_radius=8, minor_radius=2)       # a plat, c'est une surface en hauteur
    ring.apply_transform(trimesh.transformations.rotation_matrix(1.5707963267948966, [1, 0, 0]))   # debout : trou
    ring.export(path)
    return path


def test_slice_aeolis_slices_a_model_that_is_not_a_heightfield_by_default(tmp_path, capsys):
    path = _standing_torus(tmp_path)
    request = tmp_path / "req.json"
    request.write_text(_request(tmp_path, mesh=str(path), output_dir=str(tmp_path / "s"),
                                algorithm="element-aeolis"))
    assert slice_cli.slice_main(["--request", str(request)]) == 0
    result = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert result["status"] == "ok" and result["report"]["mode"] == "general"
    assert "surface en hauteur" in result["report"]["fallback_reason"] or "volume" in result["report"]["fallback_reason"]
    assert os.path.isfile(result["gcode"]) and result["layers"] > 0


def test_slice_aeolis_heightfield_mode_still_refuses_it(tmp_path, capsys):
    path = _standing_torus(tmp_path)
    request = tmp_path / "req.json"
    request.write_text(_request(tmp_path, mesh=str(path), output_dir=str(tmp_path / "s"),
                                algorithm="element-aeolis", params={"mode": "heightfield"}))
    assert slice_cli.slice_main(["--request", str(request)]) == slice_cli.EXIT_REFUSED
    result = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert result["status"] == "not_a_heightfield" and "surface en hauteur" in result["message"]
    assert not os.path.exists(tmp_path / "s" / "tore.gcode")


def test_le_cli_active_le_noyau_natif_quand_il_est_charge(monkeypatch):
    """Sans cela TetraNet retombe en silence sur TetGen : une requete ne peut pas fixer `runtime`."""
    import slice_cli
    from core.runtime import RuntimeOptions
    monkeypatch.setattr(slice_cli._cpp, "available", lambda: True)
    assert slice_cli._with_native_kernel(RuntimeOptions()).native is True
    monkeypatch.setattr(slice_cli._cpp, "available", lambda: False)
    assert slice_cli._with_native_kernel(RuntimeOptions()).native is False
