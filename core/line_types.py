"""Types de ligne d'une trajectoire : ce que dépose chaque cordon (parois, remplissage, pont, peau).

Un type est un petit entier (`uint8`) porté par polyligne dans `Layer.toolpath_kinds` (étapes 6 et 7), puis par
point dans `ToolpathPoint.line_type` (étape 8), enfin écrit dans le G-code par des étiquettes `;TYPE:...` (convention de
Cura, lue par la plupart des visionneuses) pour que l'aperçu puisse colorer les trajectoires, comme le fait
Element Aeolis (`element_aeolis/slicer.py`, `LINE_TYPES`).

Les codes sont partagés avec le noyau natif (`cpp/src/core/step6_layer.cpp`, `cpp/src/core/gcode_export.cpp`) : toute
modification ici se reporte là-bas, et inversement.
"""
from __future__ import annotations

import numpy as np

NONE = 0            # inconnu : trajet à vide, ou trajectoire sans information de type
WALL_OUTER = 1      # contour d'origine de la couche (extérieur et bord de chaque cavité)
WALL_INNER = 2      # parois décalées vers l'intérieur
INFILL = 3          # remplissage
BRIDGE = 4          # remplissage d'une zone en pont (balayé en travers de la portée)
SKIN = 5            # lissage non planaire (peau)

# Étiquette `;TYPE:` de chaque code. NONE sur un mouvement imprimé donne `CUSTOM` (étiquette générique de Cura).
LABELS = {NONE: "CUSTOM", WALL_OUTER: "WALL-OUTER", WALL_INNER: "WALL-INNER", INFILL: "FILL", BRIDGE: "BRIDGE",
          SKIN: "SKIN"}


def inherit_kinds(old_polys: list, old_kinds: list[int] | None, new_polys: list) -> list[int]:
    """Types des polylignes `new_polys`, redécoupées depuis `old_polys` (étape 7, découpe par couleur).

    Sans peinture, rien n'est redécoupé : mêmes polylignes, mêmes types. Avec peinture, chaque polyligne d'origine d'au
    moins deux points est remplacée par des tranches CONTIGUËS (`poly[a:b + 1]`) dont les arêtes la recouvrent une fois
    chacune : on les rattache à leur parente en cumulant les arêtes. Si le découpage ne se laisse pas rattacher, tout
    est rendu `NONE` (jamais un type faux).
    """
    if old_kinds is None or len(old_kinds) != len(old_polys):
        return [NONE] * len(new_polys)
    if len(new_polys) == len(old_polys) and all(len(a) == len(b) for a, b in zip(old_polys, new_polys)):
        return list(old_kinds)
    kinds: list[int] = []
    cursor = 0
    for poly, kind in zip(old_polys, old_kinds):
        edges = len(poly) - 1
        if edges < 1:
            continue                       # ni arête ni tranche (rejetée par l'étape 7)
        remaining = edges
        while remaining > 0 and cursor < len(new_polys):
            used = len(new_polys[cursor]) - 1
            if used < 1 or used > remaining:
                return [NONE] * len(new_polys)
            kinds.append(kind)
            remaining -= used
            cursor += 1
        if remaining != 0:
            return [NONE] * len(new_polys)
    if cursor != len(new_polys):
        return [NONE] * len(new_polys)
    return kinds


def inherit_flow(old_polys: list, old_flow: list | None, new_polys: list) -> list | None:
    """Facteurs de débit (`Layer.toolpath_flow`) des polylignes `new_polys`, redécoupées depuis `old_polys`.

    Même rattachement qu'`inherit_kinds` (tranches CONTIGUËS `poly[a:b + 1]`, dans le sens de la parente : l'étape 7
    ne retourne aucune polyligne) ; chaque tranche reçoit `flow[a:b + 1]`, le facteur restant celui du cordon qui
    ARRIVE à chaque point. Une tranche dont les extrémités ne sont pas celles de la parente aux indices attendus, ou un
    découpage qui ne se laisse pas rattacher, rend `None` pour toute la couche (débit 1 partout) : jamais un débit faux.
    """
    if old_flow is None:
        return None
    if len(old_flow) != len(old_polys):
        return None
    if len(new_polys) == len(old_polys) and all(len(a) == len(b) for a, b in zip(old_polys, new_polys)):
        return list(old_flow)
    flow: list = []
    cursor = 0
    for poly, factors in zip(old_polys, old_flow):
        edges = len(poly) - 1
        if edges < 1:
            continue                       # ni arête ni tranche (rejetée par l'étape 7)
        if factors is not None and len(factors) != len(poly):
            return None
        start = 0
        while start < edges and cursor < len(new_polys):
            piece = new_polys[cursor]
            used = len(piece) - 1
            if used < 1 or start + used > edges or not _same_ends(poly, start, piece):
                return None
            flow.append(None if factors is None else np.asarray(factors, dtype=float)[start:start + used + 1].copy())
            start += used
            cursor += 1
        if start != edges:
            return None
    if cursor != len(new_polys):
        return None
    return flow


def _same_ends(poly, start: int, piece) -> bool:
    """La tranche `piece` commence et finit sur les points `start` et `start + len(piece) - 1` de `poly`."""
    poly, piece = np.asarray(poly, dtype=float), np.asarray(piece, dtype=float)
    end = start + len(piece) - 1
    if poly.ndim != 2 or piece.ndim != 2 or poly.shape[1] != piece.shape[1]:
        return False
    return bool(np.allclose(poly[[start, end]], piece[[0, -1]], rtol=0.0, atol=1e-9))


def kinds_array(values) -> np.ndarray:
    """Tableau `uint8` des types (forme attendue par le noyau natif)."""
    return np.asarray(values, dtype=np.uint8)
