"""Registre des codes d'erreur (docs/erreurs/) : valide, complet (toutes les combinaisons) et à jour."""
import csv
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("gen_error_codes", ROOT / "scripts" / "gen_error_codes.py")
gen = importlib.util.module_from_spec(_spec)
sys.modules["gen_error_codes"] = gen  # requis par les dataclasses
_spec.loader.exec_module(gen)


def _registry():
    errors: list[str] = []
    reg = gen.load(errors)
    assert errors == []
    return reg


def test_registry_is_valid_and_generated_files_are_up_to_date():
    assert gen.main(["--check"]) == 0


def test_every_combination_is_listed_exactly_once():
    reg = _registry()
    with open(ROOT / "docs" / "erreurs" / "tous_les_codes.csv", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == len(gen.prefixes(reg)) * 26 * 10 * 10
    assert len({r["code"] for r in rows}) == len(rows)


def test_each_prefix_has_its_unclassified_fallback():
    reg = _registry()
    status = {r.code: r.statut for r in gen.all_rows(reg)}
    for pre in gen.prefixes(reg):
        assert status[f"{pre}.Z.0.0"] == "repli"


def test_known_solver_codes_are_verified_and_unknown_ones_unassigned():
    reg = _registry()
    status = {r.code: r.statut for r in gen.all_rows(reg)}
    assert status["FEL.S.2.2"] == "verifie"
    assert status["FEL.S.2.9"] == "non_attribue"
    assert status["FEL.S.0.1"] == "reserve"


def test_prefixes_are_pronounceable_unique_three_letter_words():
    reg = _registry()
    prefixes = gen.prefixes(reg)
    assert len(prefixes) == len(set(prefixes))
    assert all(len(p) == 3 and p.isalpha() and p.isupper() for p in prefixes)
