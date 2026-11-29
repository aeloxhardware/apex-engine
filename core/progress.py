"""
Progression REELLE a l'interieur d'une etape (R-017, RULES §5.3).

`run_pipeline` ouvre une etape avec `begin(sink)`; les boucles de l'etape appellent `report(done, total)`
(travail fait / travail a faire) ou `milestone(f)` (une fraction connue apres une phase indivisible). Rien
n'est estime : une fraction n'est emise que pour du travail effectivement termine. Sans `begin`, tout est
un no-op (tests unitaires, appels hors du pipeline).

  - la fraction est CROISSANTE dans une etape et ne vaut jamais 1.0 ici (le 1.0 est celui de `run_pipeline`) ;
  - debit limite : au plus un message par pas de `MIN_STEP` (1 %) et par `MIN_INTERVAL` (100 ms) ;
  - `phase(lo, hi)` : une sous-etape (ex. step5b dans l'etape « layers ») occupe [lo, hi] de la barre ;
  - sur fils d'execution (step6) : verrou, et la fraction monte quel que soit l'ordre d'arrivee.
"""
from __future__ import annotations

import contextlib
import time
from typing import Callable, Optional

from core import runtime

MIN_STEP = 0.01
MIN_INTERVAL = 0.1
MAX_FRACTION = 0.999

_clock = time.monotonic   # remplacable par un test (horloge simulee) ; ne porte aucun etat de run


def begin(sink: Optional[Callable[[float], None]]) -> None:
    """Ouvre une etape : `sink(fraction)` recevra des fractions croissantes dans ]0, 1[."""
    st = runtime.state()
    with st.lock:
        st.progress_sink, st.progress_last_fraction, st.progress_last_time, st.progress_scale = (
            sink, 0.0, -1e9, (0.0, 1.0))


def set_stage_switcher(switcher: Optional[Callable[[str], None]]) -> None:
    """Rappel `switcher(slug)` par lequel une etape peut en ouvrir une autre en cours de route (l'etape 1 se
    partage en « import » et « tetrahedralization », R-022). `None` : `switch_stage` ne fait rien."""
    st = runtime.state()
    with st.lock:
        st.stage_switcher = switcher


def switch_stage(slug: str) -> None:
    """Passe a l'etape `slug` (ferme l'etape courante a 1.0, ouvre `slug` a 0.0) si un orchestrateur l'a demande."""
    st = runtime.state()
    with st.lock:
        switcher = st.stage_switcher
    if switcher is not None:
        switcher(slug)


def set_substep_sink(sink: Optional[Callable[[str, float], None]]) -> None:
    """Rappel `sink(sous_etape, fraction)` des SOUS-etapes d'une etape (ex. les trois phases de TetraNet dans
    « tetrahedralization »). Independant de `begin` : la barre de l'etape garde sa propre fraction."""
    st = runtime.state()
    with st.lock:
        st.substep_sink = sink


def substep_sink() -> Optional[Callable[[str, float], None]]:
    """Le rappel des sous-etapes s'il y en a un (pour le passer a un noyau natif), sinon `None`."""
    st = runtime.state()
    with st.lock:
        return st.substep_sink


def substep(name: str, fraction: float) -> None:
    """Avancement REEL d'une sous-etape (`fraction` dans [0, 1], travail effectivement termine). No-op sans
    `set_substep_sink`. Les fils de calcul peuvent l'appeler : le rappel est lu sous verrou, appele hors verrou."""
    st = runtime.state()
    with st.lock:
        sink = st.substep_sink
    if sink is not None:
        sink(name, min(1.0, max(0.0, float(fraction))))


def end() -> None:
    st = runtime.state()
    with st.lock:
        st.progress_sink = None


@contextlib.contextmanager
def phase(lo: float, hi: float):
    """Les appels de `report`/`milestone` du bloc occupent [lo, hi] de la phase COURANTE (donc de la barre de
    l'etape hors de toute phase) : les phases s'emboitent, une sous-phase se place dans sa phase mere."""
    st = runtime.state()
    with st.lock:
        previous = st.progress_scale
        base, width = previous[0], previous[1] - previous[0]
        st.progress_scale = (base + width * lo, base + width * hi)
    try:
        yield
    finally:
        with st.lock:
            st.progress_scale = previous


def split(weights: dict) -> dict:
    """Partage [0, 1] entre les phases de poids > 0 (dans l'ordre) : `{nom: (lo, hi)}`, pour `phase(*bornes[nom])`."""
    total = sum(weights.values()) or 1.0
    bounds, acc = {}, 0.0
    for name, w in weights.items():
        bounds[name] = (acc / total, (acc + w) / total)
        acc += w
    return bounds


def milestone(fraction: float) -> None:
    """Fraction (0..1 de la phase courante) atteinte apres un travail indivisible, emise sans limite de debit
    mais toujours croissante."""
    _emit(fraction, throttle=False)


def report(done: float, total: float, span: Optional[tuple] = None) -> None:
    """`done` unites de travail terminees sur `total` ; limite de debit. `span=(lo, hi)` : ce travail occupe
    seulement [lo, hi] de la phase courante (boucle dont le nombre de tours n'est pas connu d'avance)."""
    if total > 0:
        fraction = done / total
        _emit(span[0] + (span[1] - span[0]) * fraction if span else fraction, throttle=True)


def _emit(fraction: float, throttle: bool) -> None:
    st = runtime.state()
    with st.lock:
        if st.progress_sink is None:
            return
        lo, hi = st.progress_scale
        value = min(MAX_FRACTION, lo + (hi - lo) * min(max(fraction, 0.0), 1.0))
        if value <= st.progress_last_fraction:
            return
        now = _clock()
        if throttle and (value - st.progress_last_fraction < MIN_STEP or now - st.progress_last_time < MIN_INTERVAL):
            return
        st.progress_last_fraction, st.progress_last_time = value, now
        sink = st.progress_sink
    sink(value)
