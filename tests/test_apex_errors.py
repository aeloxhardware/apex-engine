"""`ApexError` et ses codes : comportement, et accord entre le code source et le registre `docs/erreurs/registre.txt`."""
import ast
import importlib.util
import re
import sys
from pathlib import Path

import pytest

from core.errors import (ApexError, ApexFileNotFoundError, ApexMemoryError, ApexOSError, ApexRuntimeError,
                         ApexValueError, check_code, code_of)

ROOT = Path(__file__).resolve().parent.parent
SCANNED = ["element_ardor", "element_aeolis", "core", "file_io", "config"]
FAMILY = {"ApexError", "ApexValueError", "ApexRuntimeError", "ApexOSError", "ApexFileNotFoundError",
          "ApexMemoryError"}
CODE_LITERAL = re.compile(r'"([A-Z]{3}\.[A-Z]\.[0-9]\.[0-9])"')

_spec = importlib.util.spec_from_file_location("gen_error_codes", ROOT / "scripts" / "gen_error_codes.py")
gen = importlib.util.module_from_spec(_spec)
sys.modules["gen_error_codes"] = gen
_spec.loader.exec_module(gen)


def _files():
    out = [p for d in SCANNED for p in (ROOT / d).rglob("*.py") if "__pycache__" not in p.parts]
    return [*out, ROOT / "main.py", ROOT / "slice_cli.py"]


def _registry():
    errors: list[str] = []
    reg = gen.load(errors)
    assert errors == []
    return reg


def test_default_code_is_unclassified_and_explicit_code_wins():
    assert ApexError("x").code == "RUN.Z.0.0"
    err = ApexError("x", code="FEL.S.2.2")
    assert (err.code, str(err), err.to_dict()) == ("FEL.S.2.2", "x", {"code": "FEL.S.2.2", "message": "x"})
    assert ApexError.code == "RUN.Z.0.0"          # l'instance ne modifie pas la classe


@pytest.mark.parametrize("bad", ["", "fel.s.2.2", "FEL.S.2", "FEL.S.2.22", "FELS.2.2", "FEL.1.2.2", None])
def test_invalid_code_is_refused(bad):
    with pytest.raises(ValueError):
        check_code(bad)
    if bad is not None:
        with pytest.raises(ValueError):
            ApexError("x", code=bad)


@pytest.mark.parametrize("cls,builtin", [(ApexValueError, ValueError), (ApexRuntimeError, RuntimeError),
                                         (ApexOSError, OSError), (ApexFileNotFoundError, FileNotFoundError),
                                         (ApexMemoryError, MemoryError)])
def test_variants_stay_catchable_as_the_historical_builtin(cls, builtin):
    with pytest.raises(builtin) as info:
        raise cls("boom", code="NAT.L.1.1")
    assert isinstance(info.value, ApexError) and code_of(info.value) == "NAT.L.1.1"
    assert code_of(ValueError("x")) is None


def test_existing_exceptions_carry_their_documented_code():
    from element_aeolis.general import NotSliceableError
    from element_ardor.step1_types import MeshIngestError, ModelTooLargeError, SurfaceInconsistentError
    from element_ardor.step4_field_solver import FieldSolverError
    from element_ardor.step8_params import ToolpathResolutionError
    assert ModelTooLargeError(200.0, 100.0).code == "LOD.F.2.1"
    assert SurfaceInconsistentError("m", {}).code == "LOD.S.1.4"
    assert MeshIngestError("m", code="LOD.F.1.2").code == "LOD.F.1.2"
    assert FieldSolverError("m", code="FEL.S.2.2").to_dict()["code"] == "FEL.S.2.2"
    assert ToolpathResolutionError("m").code == "MAC.R.1.1"
    assert issubclass(NotSliceableError, ValueError)


def test_every_code_used_in_the_source_is_registered_and_verified():
    reg = _registry()
    verified = {c for c, e in reg.codes.items() if e.statut == "verifie"}
    fallback = re.compile(r"\.(Z\.0\.0|[A-Y]\.0\.0|[A-Y]\.[1-9]\.0)$")   # repli : « non précisé »
    for path in _files():
        if path.name == "errors.py":
            continue
        for code in CODE_LITERAL.findall(path.read_text(encoding="utf-8")):
            assert code in verified or fallback.search(code), \
                f"{path.relative_to(ROOT)} : code {code} absent du registre ou non 'verifie'"


def test_every_verified_code_proven_by_python_source_is_used_somewhere():
    reg = _registry()
    used = {c for p in _files() if p.name != "errors.py" for c in CODE_LITERAL.findall(p.read_text(encoding="utf-8"))}
    for code, entry in reg.codes.items():
        if entry.statut == "verifie" and entry.preuve.split("::")[0].endswith(".py"):
            assert code in used, f"{code} est 'verifie' (preuve {entry.preuve}) mais aucun code source ne l'emploie"


def _class_codes(trees):
    """nom de classe de la famille ApexError -> (code de classe ou None, parent)."""
    classes = {}
    for tree in trees:
        for node in ast.walk(tree):
            if isinstance(node, ast.ClassDef):
                bases = [b.id for b in node.bases if isinstance(b, ast.Name)]
                own = next((s.value.value for s in node.body if isinstance(s, ast.Assign)
                            and any(getattr(t, "id", "") == "code" for t in s.targets)
                            and isinstance(s.value, ast.Constant)), None)
                classes[node.name] = (own, bases)
    family = set(FAMILY)
    changed = True
    while changed:
        changed = False
        for name, (_, bases) in classes.items():
            if name not in family and any(b in family for b in bases):
                family.add(name)
                changed = True
    return classes, family


def _specific(name, classes):
    own, bases = classes.get(name, (None, []))
    if own and not own.endswith(".Z.0.0"):
        return True
    return any(_specific(b, classes) for b in bases if b in classes)


def test_no_raise_site_of_an_apex_error_is_left_unclassified():
    files = [p for p in _files() if p.name != "errors.py"]
    trees = {p: ast.parse(p.read_text(encoding="utf-8")) for p in files}
    classes, family = _class_codes(trees.values())
    offenders = []
    for path, tree in trees.items():
        for node in ast.walk(tree):
            if isinstance(node, ast.Raise) and isinstance(node.exc, ast.Call) \
                    and isinstance(node.exc.func, ast.Name) and node.exc.func.id in family:
                has_kw = any(k.arg == "code" for k in node.exc.keywords)
                if not has_kw and not _specific(node.exc.func.id, classes):
                    offenders.append(f"{path.relative_to(ROOT)}:{node.lineno} {node.exc.func.id}")
    assert offenders == [], "sites de levée sans code : " + ", ".join(offenders)
