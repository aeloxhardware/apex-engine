"""Regression : `zones._head_angles` plantait sur une machine XYZAB (`position_coupled_axes=[]`) avec
« seul le premier axe peut etre couple a la position » (zones.py appelait le resolveur a axe couple sans condition)."""
import numpy as np

from config.machine_profiles import load_machine_profile
from element_ardor.skin.zones import _head_angles


def _tri(centers):
    return np.repeat(centers, 3, axis=0) + np.tile(np.eye(3) * 0.1, (len(centers), 1))


def test_head_angles_xyzab_axes_libres():
    machine = load_machine_profile("apex-xyzab", with_toolhead=False)
    assert not machine.position_coupled_axes
    centers = np.array([[10.0, 5.0, 8.0], [-20.0, 3.0, 12.0]])
    normals = np.array([[0.0, 0.0, 1.0], [0.0, 0.6, 0.8]])
    angles, dev = _head_angles(machine, centers, normals, _tri(centers))
    assert angles.shape == (2, len(machine.rotation_axes))
    assert np.all(np.isfinite(dev))


def test_head_angles_machine_couplee_inchangee():
    machine = load_machine_profile(None, with_toolhead=False)
    if not machine.position_coupled_axes:
        return
    centers = np.array([[10.0, 5.0, 8.0]])
    normals = np.array([[0.0, 0.0, 1.0]])
    angles, _dev = _head_angles(machine, centers, normals, _tri(centers))
    assert angles.shape == (1, len(machine.rotation_axes))
