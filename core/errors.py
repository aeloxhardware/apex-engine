"""Erreurs Apex portant un code `PPP.Z.L.N` (registre : `docs/erreurs/registre.txt`, arbre : `docs/erreurs/ARBRE.md`).

Chaque erreur levée par le moteur est une `ApexError` : `str(exc)` reste le message lisible, `exc.code` dit OÙ et
QUOI. Le code vient du site de levée (`raise X(msg, code="FEL.S.2.2")`) ou, pour une classe qui n'a qu'un sens,
de son attribut `code`. La valeur par défaut `PPP.Z.0.0` veut dire « non classé » : un site de levée qui s'en
contente est un défaut, que `tests/test_apex_errors.py` détecte.

Les variantes ci-dessous existent pour rester capturables par les `except` historiques (`ValueError`,
`RuntimeError`, `OSError`, `MemoryError`, `FileNotFoundError`).
"""
from __future__ import annotations

import re

CODE_RE = re.compile(r"^[A-Z]{3}\.[A-Z]\.[0-9]\.[0-9]$")
UNCLASSIFIED = "RUN.Z.0.0"


def check_code(code: str) -> str:
    """Retourne `code` s'il a le format `PPP.Z.L.N`, sinon lève `ValueError`."""
    if not isinstance(code, str) or not CODE_RE.match(code):
        raise ValueError(f"code d'erreur Apex invalide : {code!r} (format attendu PPP.Z.L.N)")
    return code


class ApexError(Exception):
    """Base de toutes les erreurs du moteur. `code` : attribut de classe par défaut, surchargé par `code=`."""

    code: str = UNCLASSIFIED

    def __init__(self, *args, code: str | None = None):
        super().__init__(*args)
        if code is not None:
            self.code = check_code(code)

    def to_dict(self) -> dict:
        """Charge utile pour l'interface : le code et le message lisible."""
        return {"code": self.code, "message": str(self)}


class ApexValueError(ApexError, ValueError):
    """`ApexError` capturable comme `ValueError`."""


class ApexRuntimeError(ApexError, RuntimeError):
    """`ApexError` capturable comme `RuntimeError`."""


class ApexOSError(ApexError, OSError):
    """`ApexError` capturable comme `OSError`."""


class ApexFileNotFoundError(ApexError, FileNotFoundError):
    """`ApexError` capturable comme `FileNotFoundError`."""


class ApexMemoryError(ApexError, MemoryError):
    """`ApexError` capturable comme `MemoryError`."""


def code_of(exc: BaseException) -> str | None:
    """Le code d'une erreur Apex, `None` pour toute autre exception."""
    return exc.code if isinstance(exc, ApexError) else None
