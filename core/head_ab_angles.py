"""Angles continus d'une tete a deux axes libres (machine XYZAB, `kinematics == "head-ab"`, limite #98).

Une tete A (autour de X) puis B (autour de Y) atteint chaque direction de buse par DEUX jeux d'angles : (A, B) et
(A + 180, 180 - B). Les deux donnent la meme direction de buse ; la seconde est la meme pose tournee d'un demi-tour
autour de l'axe de la buse (R_x(A + 180) R_y(180 - B) = R_x(A) R_y(B) R_z(180)). Le G-code interpole les angles en
ligne droite : passer d'un jeu a l'autre entre deux points fait faire a la tete un demi-tour sur les deux axes, qui
traverse le plateau (Benchy, 2026-11-29 : 19 753 sauts de plus de 90 degres, pivot jusqu'a 40 mm sous le plateau).

Regle : on prend le jeu ou |B| <= 90 (pour une buse inclinee de moins de 90 degres, |A| <= 90 aussi : aucun bouclage
possible), puis, s'il reste un saut (buse a l'horizontale le long de X, ou tournee vers le bas), on choisit point par
point, parmi les jeux equivalents dans les courses des axes, celui qui bouge le moins depuis le point precedent.
"""
from __future__ import annotations

import numpy as np

from core.geometry_utils import head_directions

#: Saut entre deux points consecutifs (degres, un axe) au-dela duquel la suite n'est pas continue.
MAX_STEP_DEG = 90.0
_SAME_DIRECTION = 1e-9


def _wrap(a: np.ndarray) -> np.ndarray:
    return (a + 180.0) % 360.0 - 180.0


def _in_range(ang: np.ndarray, axes) -> np.ndarray:
    ok = np.ones(len(ang), dtype=bool)
    for j, spec in enumerate(axes):
        lo, hi = map(float, spec.angle_range_deg)
        ok &= (ang[:, j] >= lo - 1e-9) & (ang[:, j] <= hi + 1e-9)
    return ok


def _dual(ang: np.ndarray, axes) -> tuple[np.ndarray, np.ndarray]:
    """Jeu equivalent (A + 180, 180 - B) et masque des points ou il donne bien la meme direction, dans les courses."""
    dual = np.stack([_wrap(ang[:, 0] + 180.0), _wrap(180.0 - ang[:, 1])], axis=1)
    same = np.max(np.abs(head_directions(dual, axes) - head_directions(ang, axes)), axis=1) < _SAME_DIRECTION
    return dual, same & _in_range(dual, axes)


def _candidates(row: np.ndarray, axes) -> list[np.ndarray]:
    """Jeux equivalents d'un point : lui-meme, son dual, et leurs decalages de 360 degres dans les courses."""
    out = []
    dual, ok = _dual(row[None, :], axes)
    for base in ([row, dual[0]] if ok[0] else [row]):
        for s0 in (-360.0, 0.0, 360.0):
            for s1 in (-360.0, 0.0, 360.0):
                cand = base + np.array([s0, s1])
                if _in_range(cand[None, :], axes)[0]:
                    out.append(cand)
    return out


def _greedy(ang: np.ndarray, axes) -> np.ndarray:
    out = ang.copy()
    for i in range(1, len(out)):
        if np.max(np.abs(out[i] - out[i - 1])) <= MAX_STEP_DEG:
            continue
        cands = _candidates(out[i], axes)
        out[i] = min(cands, key=lambda c: float(np.max(np.abs(c - out[i - 1]))))
    return out


def jumps(ang: np.ndarray) -> int:
    """Nombre de pas entre points consecutifs ou un axe bouge de plus de `MAX_STEP_DEG`."""
    ang = np.asarray(ang, dtype=float)
    if len(ang) < 2:
        return 0
    return int(np.count_nonzero(np.max(np.abs(np.diff(ang, axis=0)), axis=1) > MAX_STEP_DEG))


def continuous_angles(angles, axes) -> np.ndarray:
    """(N, 2) angles en degres -> (N, 2) memes directions de buse, suite sans demi-tour (voir le module)."""
    ang = np.array(angles, dtype=float).reshape(-1, 2) if len(angles) else np.zeros((0, 2))
    if len(ang) == 0 or len(axes) != 2:
        return ang
    dual, ok = _dual(ang, axes)
    pick = ok & (np.abs(dual[:, 1]) < np.abs(ang[:, 1]) - 1e-12)
    ang[pick] = dual[pick]
    if jumps(ang):
        ang = _greedy(ang, axes)
    return ang
