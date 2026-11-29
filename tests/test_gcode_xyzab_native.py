"""Corps du G-code XYZAB en C++ (cpp/src/core/gcode_xyzab.cpp) : meme texte que la version Python (oracle), quel que
soit le nombre de fils. Les nombres peuvent differer d'une unite du dernier chiffre (sin et cos de la bibliotheque C
contre ceux de numpy, au dernier bit pres) ; les mots, leur ordre et le nombre de lignes doivent etre identiques."""
from __future__ import annotations

import re

import numpy as np
import pytest

from config.machine_profiles import load_machine_profile
from core import _cpp, runtime
from file_io import gcode_xyzab as X
from file_io.gcode_export import GcodeParams

pytestmark = pytest.mark.skipif(not (_cpp.available() and hasattr(_cpp.module(), "gcode_xyzab_body")),
                                reason="noyau C++ sans gcode_xyzab_body")
_NUMBER = re.compile(r"(-?\d+\.\d+)")


@pytest.fixture(scope="module")
def machine():
    return load_machine_profile("apex-xyzab", with_toolhead=False)


def _toolpath(n: int, seed: int) -> dict:
    """Marche aleatoire : impressions, petits et longs trajets a vide, angles qui tournent (decoupages), types."""
    rng = np.random.default_rng(seed)
    step = rng.normal(0.0, 1.0, (n, 3)) * np.where(rng.random(n) < 0.05, 12.0, 0.8)[:, None]
    pos = np.cumsum(step, axis=0) + np.array([0.0, 0.0, 30.0])
    ang = np.cumsum(rng.normal(0.0, 6.0, (n, 2)), axis=0)
    ang = (ang + 180.0) % 360.0 - 180.0
    ext = np.where(rng.random(n) < 0.8, 1.0, 0.0)
    return {"position": pos, "axis_angles": ang, "extrusion": ext, "is_skin": rng.random(n) < 0.1,
            "line_type": rng.integers(0, 4, n).astype(np.uint8)}


def _export(toolpath, machine, native: bool, workers=None):
    with runtime.use(runtime.RuntimeOptions(native=native, gcode_workers=workers)):
        assert X._native_body_available() is native
        return X.export(toolpath, machine, GcodeParams())


def _same_text(a: list[str], b: list[str], decimals: int) -> None:
    assert len(a) == len(b)
    unit = 10.0 ** -decimals
    for la, lb in zip(a, b):
        if la == lb:
            continue
        assert _NUMBER.sub("#", la) == _NUMBER.sub("#", lb), (la, lb)
        va = np.array(_NUMBER.findall(la), dtype=float)
        vb = np.array(_NUMBER.findall(lb), dtype=float)
        assert np.all(np.abs(va - vb) <= unit * 1.01), (la, lb)


@pytest.mark.parametrize("seed", [0, 1])
def test_native_body_matches_python(machine, seed):
    tp = _toolpath(6000, seed)
    py_lines, py_rep = _export(tp, machine, native=False)
    cpp_lines, cpp_rep = _export(tp, machine, native=True)
    assert py_rep.subdivided_moves > 0 and py_rep.retractions > 0      # le cas couvre decoupages et retractions
    _same_text(py_lines, cpp_lines, GcodeParams().decimals)
    for name in ("moves", "subdivided_moves", "retractions", "travels", "tip_below_plate", "lines"):
        assert getattr(cpp_rep, name) == getattr(py_rep, name), name
    for name in ("tip_z_min", "filament_mm", "print_time_s"):
        assert getattr(cpp_rep, name) == pytest.approx(getattr(py_rep, name), abs=1e-9), name
    for name in ("fw_x_range", "fw_y_range", "fw_z_range"):
        np.testing.assert_allclose(getattr(cpp_rep, name), getattr(py_rep, name), atol=1e-9)


def test_native_text_does_not_depend_on_thread_count(machine):
    tp = _toolpath(20000, 3)
    one, _ = _export(tp, machine, native=True, workers=1)
    many, _ = _export(tp, machine, native=True, workers=5)
    assert one == many


def test_native_body_without_types_or_split(machine):
    tp = _toolpath(500, 4)
    del tp["line_type"]
    with runtime.use(runtime.RuntimeOptions(native=False)):
        py_lines, _ = X.export(tp, machine, GcodeParams(max_tip_deviation=None))
    with runtime.use(runtime.RuntimeOptions(native=True)):
        cpp_lines, rep = X.export(tp, machine, GcodeParams(max_tip_deviation=None))
    assert rep.subdivided_moves == 0
    _same_text(py_lines, cpp_lines, GcodeParams().decimals)
