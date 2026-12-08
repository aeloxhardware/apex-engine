"""
Protocole d'appel du tranchage (apex/integration/RULES.md, §5 ; contrats C2 et C3).

    python main.py steps [--algorithm element-ardor|element-aeolis]
    python main.py slice --request <requete.json>

`requete.json` :
    {
      "contract": 4,                      # APEX_CONTRACT_VERSION, obligatoire
      "mesh": "chemin/modele.stl",        # obligatoire
      "output_dir": "chemin/sortie",      # obligatoire, cree si absent
      "output_name": "modele.gcode",      # facultatif (defaut : <nom du maillage>.gcode)
      "algorithm": "element-ardor",       # facultatif ; "element-aeolis" : tranchage non planaire
      "params": { ... },                  # element-ardor : PipelineParams ; element-aeolis : AeolisSliceParams
                                          #   (partiel, schema C1)
      "gcode_params": { ... }             # GcodeParams, partiel (element-ardor seulement : refuse avec aeolis)
    }
Un champ inconnu, a n'importe quel niveau, est une ERREUR (code 2).

Sorties :
  - sortie d'erreur : une ligne JSON par evenement, `{"type":"step","slug":..,"fraction":..}` ou
    `{"type":"log","level":..,"message":..}` ; la progression vient UNIQUEMENT des etapes du
    moteur, jamais d'une minuterie. Le journal libre du pipeline est aussi envoye ici ;
  - sortie standard : un seul objet JSON, derniere ligne (le resultat).
Codes de sortie : 0 reussi ; 2 requete invalide ; 3 modele refuse ; 1 plantage.
Element Aeolis : etapes de `element_aeolis.slicer.AEOLIS_STEPS` ; un maillage qui n'est pas une surface en hauteur est
refuse avec le statut `not_a_heightfield` (code 3).
Le G-code est ecrit sous un nom temporaire puis renomme : un G-code present est complet.
"""
from __future__ import annotations

import argparse
import contextlib
import dataclasses
import json
import os
import sys
import time
import traceback

import numpy as np

from config import schema
from core import _cpp, preview as _core_preview, progress as _core_progress, runtime
from core.errors import code_of

EXIT_OK, EXIT_ERROR, EXIT_INVALID, EXIT_REFUSED = 0, 1, 2, 3

_REQUEST_FIELDS = {"contract", "mesh", "output_dir", "output_name", "algorithm", "params", "gcode_params"}
_REQUIRED_FIELDS = ("contract", "mesh", "output_dir")


class InvalidRequest(ValueError):
    """Requete mal formee, version du contrat differente, champ inconnu ou valeur refusee."""


ALGORITHMS = ("element-ardor", "element-aeolis")
DEFAULT_ALGORITHM = "element-ardor"


def _steps(algorithm: str = "element-ardor") -> list[dict]:
    """Etapes de progression d'un algorithme ; Element Ardor par defaut (pipeline principal)."""
    if algorithm == "element-aeolis":
        import importlib
        aeolis = importlib.import_module("element_aeolis.slicer")
        return [{"slug": slug, "label": label} for slug, label in aeolis.AEOLIS_STEPS]
    from main import PIPELINE_STEPS
    return [{"slug": slug, "label": label} for slug, label in PIPELINE_STEPS] + \
        [{"slug": "export", "label": "Ecriture du G-code"}]


def _json_default(value):
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating,)):
        return float(value)
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, (set, tuple)):
        return list(value)
    return str(value)


def _dumps(obj) -> str:
    return json.dumps(obj, default=_json_default, ensure_ascii=False, allow_nan=False)


def _error_extra(exc: BaseException) -> dict:
    """`error_code` (PPP.Z.L.N, docs/erreurs/) quand l'erreur est une `ApexError`, sinon rien."""
    code = code_of(exc)
    return {"error_code": code} if code else {}


def _clean(obj):
    """Remplace les flottants non finis (inf/nan) par None : le JSON strict les refuse."""
    if isinstance(obj, dict):
        return {k: _clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [_clean(v) for v in obj]
    if isinstance(obj, (float, np.floating)) and not np.isfinite(obj):
        return None
    return obj


def _emit(stream, event: dict) -> None:
    print(_dumps(_clean(event)), file=stream, flush=True)


def steps_main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="main.py steps",
                                     description="Liste des etapes affichees pendant le tranchage.")
    parser.add_argument("--algorithm", choices=ALGORITHMS, default="element-ardor",
                        help="Algorithme de tranchage (defaut : element-ardor).")
    args = parser.parse_args(argv)
    print(_dumps({"contract": schema.APEX_CONTRACT_VERSION, "algorithm": args.algorithm,
                  "steps": _steps(args.algorithm)}), flush=True)
    return EXIT_OK


def parse_request(text: str) -> dict:
    """Valide la requete (structure, version, champs) et rend ses objets : chemins, `PipelineParams`
    et `GcodeParams` complets. Ne touche ni au maillage ni au disque."""
    try:
        data = json.loads(text)
    except json.JSONDecodeError as exc:
        raise InvalidRequest(f"requete illisible (JSON invalide) : {exc}") from exc
    if not isinstance(data, dict):
        raise InvalidRequest("la requete doit etre un objet JSON")
    unknown = sorted(set(data) - _REQUEST_FIELDS)
    if unknown:
        raise InvalidRequest(f"champ(s) inconnu(s) dans la requete : {unknown}")
    missing = [name for name in _REQUIRED_FIELDS if name not in data]
    if missing:
        raise InvalidRequest(f"champ(s) obligatoire(s) absent(s) : {missing}")
    contract = data["contract"]
    if isinstance(contract, bool) or contract != schema.APEX_CONTRACT_VERSION:
        raise InvalidRequest(f"version du contrat {contract!r} refusee : le moteur est a la version "
                             f"{schema.APEX_CONTRACT_VERSION}")
    for name in ("mesh", "output_dir") + (("output_name",) if "output_name" in data else ()):
        if not isinstance(data[name], str) or not data[name]:
            raise InvalidRequest(f"{name} : chemin attendu (chaine non vide)")
    name = data.get("output_name")
    if name is not None and (os.path.basename(name) != name or name in (".", "..")):
        raise InvalidRequest("output_name : un nom de fichier, sans dossier")

    algorithm = data.get("algorithm", DEFAULT_ALGORITHM)
    if algorithm not in ALGORITHMS:
        raise InvalidRequest(f"algorithm : {algorithm!r} inconnu (attendu : {', '.join(ALGORITHMS)})")
    if algorithm == "element-aeolis":
        if "gcode_params" in data:
            raise InvalidRequest("gcode_params : sans objet avec element-aeolis (G-code cartesien, pas de pivot) ; "
                                 "les reglages d'impression sont dans params")
        import importlib
        aeolis = importlib.import_module("element_aeolis.slicer")
        try:
            params = schema.from_jsonable(aeolis.SliceParams, data.get("params", {}), base=aeolis.SliceParams())
        except (ValueError, TypeError, KeyError) as exc:
            raise InvalidRequest(str(exc)) from exc
        return {"algorithm": algorithm, "mesh": data["mesh"], "output_dir": data["output_dir"],
                "output_name": name, "params": params, "gcode_params": None}

    from file_io.gcode_export import GcodeParams
    from file_io.pivot_length import current_pivot_to_tip
    from main import PipelineParams

    try:
        params = schema.from_jsonable(PipelineParams, data.get("params", {}), base=PipelineParams())
        gcode_base = GcodeParams(pivot_to_tip=current_pivot_to_tip()[0], strict=True)
        gcode_params = schema.from_jsonable(GcodeParams, data.get("gcode_params", {}), base=gcode_base)
    except (ValueError, TypeError, KeyError) as exc:
        raise InvalidRequest(str(exc)) from exc
    params = dataclasses.replace(params, runtime=_with_native_kernel(params.runtime))
    return {"algorithm": algorithm, "mesh": data["mesh"], "output_dir": data["output_dir"], "output_name": name,
            "params": params, "gcode_params": gcode_params}


def _with_native_kernel(options):
    """Le CLI est l'appelant : il emprunte le noyau C++ des qu'il est charge (decision du 2026-10-27, l'application
    lance toujours le moteur avec son noyau). Le moteur ne lit plus l'environnement et une requete ne peut pas fixer
    `runtime` : sans cela TetraNet retomberait en silence sur TetGen. Noyau absent : options inchangees (Python)."""
    return dataclasses.replace(options, native=True) if _cpp.available() else options


def export_refusal_message(report, gcode_params) -> str:
    """Pourquoi `strict` a refuse d'ecrire le G-code, avec les chiffres du rapport (accord en nombre)."""
    causes = []
    n = int(report.tip_below_plate)
    if n > 0:
        depth = max(0.0, -float(report.tip_z_min))
        causes.append(f"la pointe de la buse passerait sous le plateau pour {n} mouvement{'s' if n > 1 else ''}"
                      f" (jusqu'à {depth:.2f} mm sous le plateau)".replace(".", ","))
    limit = gcode_params.max_y_turns
    if limit is not None and report.y_turns > limit:
        causes.append(f"la rotation cumulée de l'axe Y ({report.y_turns:.1f} tours) dépasse la limite "
                      f"({limit:.1f} tours)".replace(".", ","))
    if not causes:
        causes.append("un garde-fou de l'export a refusé l'écriture")
    return "Le G-code n'a pas été écrit : " + " ; ".join(causes) + "."


def _result(status: str, **fields) -> dict:
    out = {"status": status, "contract": schema.APEX_CONTRACT_VERSION}
    out.update(fields)
    return out


def _counts(result) -> dict:
    return {
        "layers": len(result.layers),
        "toolpath_points": len(result.adjusted_toolpath.points),
        "step8_unreachable_orientations": len(result.step8_diagnostics),
        "collisions_detected": len(result.collision_report.events),
        "collisions_unresolved": len(result.adjustment_report.unresolved_collisions),
        "adjustments": len(result.adjustment_report.entries),
        "adjustment_converged": bool(result.adjustment_report.converged),
    }


def _slice_aeolis(request, final_path, temp_path, progress, log, real_stdout, refuse) -> int:
    """Element Aeolis : meme protocole que le pipeline principal (etapes de `AEOLIS_STEPS`, un objet resultat).
    Par defaut (`mode: auto`) tout maillage se tranche : le moteur « surface en hauteur » quand le modele en est une
    ET que la buse y passe, sinon le tranchage general (`report.mode`, `report.fallback_reason`). Refus type (code 3) :
    `not_a_heightfield` avec `mode: heightfield` seulement, et `not_sliceable` pour un maillage vide ou ouvert."""
    import importlib
    aeolis = importlib.import_module("element_aeolis.slicer")
    heightfield = importlib.import_module("element_aeolis.heightfield")
    general = importlib.import_module("element_aeolis.general")
    try:
        with contextlib.redirect_stdout(log):
            gcode, report = aeolis.slice_path(request["mesh"], request["params"], progress=progress)
        with open(temp_path, "w", encoding="utf-8", newline="\n") as handle:
            handle.write(gcode)
        os.replace(temp_path, final_path)
    except heightfield.NotAHeightfieldError as exc:
        with contextlib.suppress(FileNotFoundError):
            os.remove(temp_path)
        return refuse("not_a_heightfield", EXIT_REFUSED,
                      f"Ce modele n'est pas une surface en hauteur, Element Aeolis ne peut pas le trancher : {exc}",
                      algorithm="element-aeolis", **_error_extra(exc))
    except general.NotSliceableError as exc:
        with contextlib.suppress(FileNotFoundError):
            os.remove(temp_path)
        return refuse("not_sliceable", EXIT_REFUSED, f"Element Aeolis ne peut pas trancher ce modele : {exc}",
                      algorithm="element-aeolis", **_error_extra(exc))
    except Exception as exc:  # plantage : code 1, jamais un G-code incomplet
        with contextlib.suppress(FileNotFoundError):
            os.remove(temp_path)
        traceback.print_exc(file=log)
        return refuse("error", EXIT_ERROR, f"{type(exc).__name__} : {exc}", **_error_extra(exc))
    finally:
        _core_progress.end()
    warnings = []
    if report.head.colliding_points:
        warnings.append({"code": "head_collisions", "count": int(report.head.colliding_points)})
    print(_dumps(_clean(_result(
        "ok", algorithm="element-aeolis", gcode=os.path.abspath(final_path), report=dataclasses.asdict(report),
        placement_offset_z=report.offset[2], layers=report.layer_count + report.intermediate_layer_count,
        collisions_detected=report.head.colliding_points, warnings=warnings))), file=real_stdout, flush=True)
    return EXIT_OK


def _slice_ardor(request: dict, final_path: str, temp_path: str, progress, log, real_stdout, refuse) -> int:
    from main import export_gcode_checked, run_pipeline
    from element_ardor.step1_ingest import MeshIngestError, SurfaceInconsistentError

    def substep(slug: str, sub: str, fraction: float) -> None:
        """Avancement reel d'une sous-etape (TetraNet : prepare / tetrahedralize / verify)."""
        _emit(log, {"type": "substep", "slug": slug, "sub": sub, "fraction": float(fraction)})

    started: dict = {}

    def timed_progress(stage: str, fraction: float) -> None:
        """Note le debut reel de chaque etape (duree de la tetraedralisation dans l'apercu), puis avance."""
        started.setdefault(stage, time.monotonic())
        progress(stage, fraction)

    def tet_seconds() -> float:
        """Duree mesuree de la tetraedralisation. Sans jalon de bascule (l'etape n'a commence qu'a la fin de
        l'ingestion), elle est comptee depuis le debut de l'import, qui la contient."""
        now = time.monotonic()
        start = started.get("tetrahedralization", now)
        if now - start < 0.05:
            start = started.get("import", start)
        return round(now - start, 2)

    def tet_mesh(coords: np.ndarray, total: int) -> None:
        """Apercu du maillage tetraedrique (core/preview.py) : fichier float32 a cote du G-code, puis une ligne
        {type: 'tet_mesh'} qui le designe, avec la duree mesuree et le mailleur ; l'interface l'anime pendant la
        suite du tranchage."""
        path = os.path.join(os.path.dirname(final_path), "apercu_tetraedres.f32")
        coords.astype("<f4", copy=False).tofile(path)
        _emit(log, {"type": "tet_mesh", "path": os.path.abspath(path), "tets": int(coords.shape[0]), "total": total,
                    "seconds": tet_seconds(), "mesher": str(getattr(request["params"], "mesher", "tetgen"))})

    def field(samples: np.ndarray, start: np.ndarray) -> None:
        """Apercu du champ de chaleur (core/preview.py) : echantillon float32 (n x 7) a cote du G-code, puis une ligne
        {type: 'field'} avec le point de depart de la chaleur ; l'interface en tire l'arbre de diffusion."""
        path = os.path.join(os.path.dirname(final_path), "apercu_champ.f32")
        samples.astype("<f4", copy=False).tofile(path)
        _emit(log, {"type": "field", "path": os.path.abspath(path), "samples": int(samples.shape[0]),
                    "start": [float(v) for v in start]})

    _core_preview.set_tet_mesh_sink(tet_mesh)
    _core_preview.set_field_sink(field)
    try:
        # Le journal libre du pipeline (print) va sur la sortie d'erreur : la sortie standard ne
        # porte que le resultat.
        with runtime.use(request["params"].runtime), contextlib.redirect_stdout(log):
            result = run_pipeline(request["mesh"], request["params"], progress=timed_progress, substep=substep)
            progress("export", 0.0)
            _core_progress.begin(lambda fraction: progress("export", fraction))   # R-017
            try:
                _lines, report = export_gcode_checked(result.adjusted_toolpath, request["params"], temp_path,
                                                      gcode_params=request["gcode_params"])
            finally:
                _core_progress.end()
        if not report.written:
            with contextlib.suppress(FileNotFoundError):
                os.remove(temp_path)
            return refuse("export_refused", EXIT_REFUSED,
                          export_refusal_message(report, request["gcode_params"]),
                          report=dataclasses.asdict(report), **_counts(result))
        os.replace(temp_path, final_path)
        progress("export", 1.0)
    except MeshIngestError as exc:
        code = "surface_inconsistent" if isinstance(exc, SurfaceInconsistentError) else "model_refused"
        return refuse(code, EXIT_REFUSED, str(exc), diagnostic=getattr(exc, "diagnostic", None), **_error_extra(exc))
    except Exception as exc:  # plantage : code 1, trace sur la sortie d'erreur, jamais un G-code incomplet
        with contextlib.suppress(FileNotFoundError):
            os.remove(temp_path)
        traceback.print_exc(file=log)
        return refuse("error", EXIT_ERROR, f"{type(exc).__name__} : {exc}", **_error_extra(exc))
    finally:
        _core_progress.end()   # R-017 : jamais de rappel vers `log`, qui va etre ferme
        _core_progress.set_stage_switcher(None)
        _core_preview.set_tet_mesh_sink(None)
        _core_preview.set_field_sink(None)
        _remove_previews(final_path)
    _print_ok(result, report, final_path, real_stdout)
    return EXIT_OK


def _remove_previews(final_path: str) -> None:
    """Les apercus sont lus par l'interface des leur annonce : rien ne reste a cote du G-code."""
    for name in ("apercu_tetraedres.f32", "apercu_champ.f32"):
        with contextlib.suppress(FileNotFoundError):
            os.remove(os.path.join(os.path.dirname(final_path), name))


def _print_ok(result, report, final_path: str, real_stdout) -> None:
    """Ligne de resultat `ok` (sortie standard) d'un tranchage Element Ardor reussi."""
    warnings = []
    if result.adjustment_report.unresolved_collisions:
        warnings.append({"code": "collisions_unresolved",
                         "count": len(result.adjustment_report.unresolved_collisions)})
    ingest = result.ingest_report
    print(_dumps(_clean(_result(
        "ok", gcode=os.path.abspath(final_path), report=dataclasses.asdict(report),
        placement_offset_z=getattr(ingest, "placement_offset_z", None),
        platform_z=getattr(ingest, "platform_z_used", None),
        warnings=warnings, **_counts(result)))), file=real_stdout, flush=True)


def slice_main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(prog="main.py slice", description="Tranche un modele selon une requete JSON.")
    parser.add_argument("--request", required=True, help="Fichier requete.json.")
    args = parser.parse_args(argv)
    real_stdout, log = sys.stdout, sys.stderr

    def refuse(status: str, code: int, message: str, **extra) -> int:
        _emit(log, {"type": "log", "level": "error", "code": status, "message": message})
        print(_dumps(_clean(_result(status, message=message, **extra))), file=real_stdout, flush=True)
        return code

    try:
        with open(args.request, encoding="utf-8") as handle:
            request = parse_request(handle.read())
    except OSError as exc:
        return refuse("invalid_request", EXIT_INVALID, f"requete illisible : {exc}")
    except InvalidRequest as exc:
        return refuse("invalid_request", EXIT_INVALID, str(exc))
    if not os.path.isfile(request["mesh"]):
        return refuse("invalid_request", EXIT_INVALID, f"maillage introuvable : {request['mesh']}")

    os.makedirs(request["output_dir"], exist_ok=True)
    name = request["output_name"] or os.path.splitext(os.path.basename(request["mesh"]))[0] + ".gcode"
    final_path = os.path.join(request["output_dir"], name)
    temp_path = final_path + ".part"
    for stale in (temp_path,):
        with contextlib.suppress(FileNotFoundError):
            os.remove(stale)

    def progress(slug: str, fraction: float) -> None:
        _emit(log, {"type": "step", "slug": slug, "fraction": float(fraction)})

    if request["algorithm"] == "element-aeolis":
        return _slice_aeolis(request, final_path, temp_path, progress, log, real_stdout, refuse)
    return _slice_ardor(request, final_path, temp_path, progress, log, real_stdout, refuse)
