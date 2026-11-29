"""Machine XYZAB : un seul des deux jeux d'angles equivalents, sans demi-tour de tete (limite #98)."""
from __future__ import annotations

import numpy as np
import pytest

from config.machine_profiles import load_machine_profile
from core import head_ab_angles as H
from core.geometry_utils import head_directions
from file_io import gcode_xyzab as X
from file_io.gcode_export import GcodeParams


@pytest.fixture(scope="module")
def machine():
    return load_machine_profile("apex-xyzab", with_toolhead=False)


def _mixed(n: int, seed: int) -> np.ndarray:
    """Angles a moins de 40 degres de la verticale, ecrits au hasard dans l'un ou l'autre jeu equivalent."""
    rng = np.random.default_rng(seed)
    ang = np.cumsum(rng.normal(0.0, 2.0, (n, 2)), axis=0).clip(-40.0, 40.0)
    flip = rng.random(n) < 0.5
    ang[flip] = np.stack([H._wrap(ang[flip, 0] + 180.0), H._wrap(180.0 - ang[flip, 1])], axis=1)
    return ang


def test_dual_set_gives_the_same_nozzle_direction(machine):
    ang = _mixed(500, 0)
    out = H.continuous_angles(ang, machine.rotation_axes)
    assert np.allclose(head_directions(out, machine.rotation_axes), head_directions(ang, machine.rotation_axes),
                       atol=1e-12)


def test_no_half_turn_between_points(machine):
    ang = _mixed(2000, 1)
    assert H.jumps(ang) > 100
    out = H.continuous_angles(ang, machine.rotation_axes)
    assert H.jumps(out) == 0
    assert np.abs(out).max() <= 40.0 + 1e-9         # le jeu |B| <= 90 : la tete reste du cote de la verticale


def test_vertical_written_both_ways_becomes_zero(machine):
    ang = np.array([[-180.0, -180.0], [0.0, 0.0], [180.0, -180.0], [-0.0, -0.0], [-180.0, -180.0]])
    out = H.continuous_angles(ang, machine.rotation_axes)
    assert np.allclose(out, 0.0)


def test_polar_machine_has_no_dual_set():
    """Sur l'Aetheris-4 (C puis B), (C + 180, 180 - B) n'est pas la meme direction : jamais pris pour equivalent
    (et les appelants ne corrigent que les machines `head-ab`)."""
    aetheris = load_machine_profile("aetheris-4", with_toolhead=False)
    _dual, ok = H._dual(np.array([[10.0, 20.0], [-170.0, 60.0]]), aetheris.rotation_axes)
    assert not ok.any()


def test_gcode_never_sends_the_pivot_under_the_plate(machine):
    n = 400
    pos = np.column_stack([np.linspace(-20, 20, n), np.zeros(n), np.full(n, 0.2)])
    tp = {"position": pos, "axis_angles": _mixed(n, 2) * 0.0 + _flip_every_other(n), "extrusion": np.ones(n)}
    lines, _rep = X.export(tp, machine, GcodeParams())
    z = [float(w[1:]) for line in lines if line.startswith("G01") for w in line.split() if w.startswith("Z")]
    assert min(z) > 39.0                              # pivot = pointe + 40 mm, buse verticale


def _flip_every_other(n: int) -> np.ndarray:
    ang = np.zeros((n, 2))
    ang[::2] = [-180.0, -180.0]
    return ang
