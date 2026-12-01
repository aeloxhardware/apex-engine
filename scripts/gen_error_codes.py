#!/usr/bin/env python3
"""Génère l'arborescence complète des codes d'erreur Apex à partir de `docs/erreurs/registre.txt`.

Format d'un code : PPP.Z.L.N (3 lettres, 1 lettre, 1 chiffre, 1 chiffre), chaque niveau dépendant du précédent.
Toutes les combinaisons sont produites ; celles que le registre n'attribue pas sont marquées `non_attribue`.

    python scripts/gen_error_codes.py            écrit les fichiers générés
    python scripts/gen_error_codes.py --check    échoue si le registre est invalide ou si les fichiers sont périmés

Fichiers générés (dans `docs/erreurs/`) : `tous_les_codes.csv`, `ARBRE.md`, `arbre/<PPP>.md`.
"""
from __future__ import annotations

import csv
import io
import re
import sys
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIR = ROOT / "docs" / "erreurs"
ZONES = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
RESERVED_ZONE = "Z"
STATUTS = {"V": "verifie", "H": "hypothese"}
GRAVITES = {"F", "D", "S"}
BALISES = {"entree", "geometrie", "numerique", "ressource", "natif", "machine", "interne", "contrat", "rig"}
CODE_RE = re.compile(r"^[A-Z]{3}(\.[A-Y](\.[1-9](\.[1-9])?)?)?$")


@dataclass
class Code:
    label: str
    statut: str = ""
    gravite: str = ""
    balise: str = ""
    preuve: str = ""


@dataclass
class Registry:
    nodes: dict[str, str] = field(default_factory=dict)   # préfixe, zone, emplacement -> libellé
    codes: dict[str, Code] = field(default_factory=dict)  # PPP.Z.L.N -> Code


def _parse_line(line: str, number: int, reg: Registry, errors: list[str]) -> None:
    cells = [c.strip() for c in line.split("|")]
    code, label = cells[0], cells[1] if len(cells) > 1 else ""
    if not CODE_RE.match(code) or not label:
        errors.append(f"ligne {number} : code ou libellé invalide : {line!r}")
        return
    depth = code.count(".") + 1
    parent = code.rsplit(".", 1)[0] if depth > 1 else ""
    if parent and parent not in reg.nodes:
        errors.append(f"ligne {number} : parent absent pour {code}")
    if code in reg.nodes or code in reg.codes:
        errors.append(f"ligne {number} : code en double : {code}")
    if depth < 4:
        reg.nodes[code] = label
        return
    cells += [""] * (6 - len(cells))
    statut, gravite, balise, preuve = cells[2], cells[3], cells[4], cells[5]
    if statut not in STATUTS or gravite not in GRAVITES or balise not in BALISES:
        errors.append(f"ligne {number} : statut, gravité ou balise invalide pour {code}")
    if statut == "V" and not preuve:
        errors.append(f"ligne {number} : {code} est vérifié mais sans preuve")
    reg.codes[code] = Code(label, STATUTS.get(statut, ""), gravite, balise, preuve)


def _check_proof(code: str, preuve: str, errors: list[str]) -> None:
    path, _, symbol = preuve.partition("::")
    target = ROOT / path
    if not target.is_file():
        errors.append(f"{code} : fichier de preuve introuvable : {path}")
    elif symbol and symbol not in target.read_text(encoding="utf-8", errors="replace"):
        errors.append(f"{code} : le symbole {symbol!r} n'apparaît pas dans {path}")


def load(errors: list[str]) -> Registry:
    reg = Registry()
    text = (DIR / "registre.txt").read_text(encoding="utf-8")
    for number, line in enumerate(text.splitlines(), 1):
        if line.strip() and not line.lstrip().startswith("#"):
            _parse_line(line, number, reg, errors)
    for code, entry in reg.codes.items():
        if entry.preuve:
            _check_proof(code, entry.preuve, errors)
    return reg


@dataclass
class Row:
    code: str
    statut: str
    gravite: str
    balise: str
    libelle: str
    chemin: str
    preuve: str


def _row(reg: Registry, pre: str, zone: str, loc: int, nat: int) -> Row:
    code = f"{pre}.{zone}.{loc}.{nat}"
    pre_label = reg.nodes[pre]
    if zone == RESERVED_ZONE:
        if loc == 0 and nat == 0:
            return Row(code, "repli", "", "", f"erreur non classée dans : {pre_label}", "", "")
        return Row(code, "reserve", "", "", "(réservé : la zone Z n'a qu'un code, Z.0.0)", "", "")
    zone_label = reg.nodes.get(f"{pre}.{zone}")
    if zone_label is None:
        return Row(code, "non_attribue", "", "", "(non attribué)", "", "")
    path = zone_label
    if loc == 0:
        if nat == 0:
            return Row(code, "repli", "", "", f"{zone_label} : emplacement non précisé", path, "")
        return Row(code, "reserve", "", "", "(réservé : l'emplacement 0 n'a pas de détail)", path, "")
    loc_label = reg.nodes.get(f"{pre}.{zone}.{loc}")
    if loc_label is None:
        return Row(code, "non_attribue", "", "", "(non attribué)", path, "")
    path += f" > {loc_label}"
    if nat == 0:
        return Row(code, "repli", "", "", f"{loc_label} : nature non précisée", path, "")
    entry = reg.codes.get(code)
    if entry is None:
        return Row(code, "non_attribue", "", "", "(non attribué)", path, "")
    return Row(code, entry.statut, entry.gravite, entry.balise, entry.label, path, entry.preuve)


def prefixes(reg: Registry) -> list[str]:
    return sorted(k for k in reg.nodes if "." not in k)


def all_rows(reg: Registry) -> list[Row]:
    return [_row(reg, pre, z, loc, nat)
            for pre in prefixes(reg) for z in ZONES for loc in range(10) for nat in range(10)]


def render_csv(rows: list[Row]) -> str:
    out = io.StringIO()
    writer = csv.writer(out, lineterminator="\n")
    writer.writerow(["code", "statut", "gravite", "balise", "libelle", "chemin", "preuve"])
    for r in rows:
        writer.writerow([r.code, r.statut, r.gravite, r.balise, r.libelle, r.chemin, r.preuve])
    return out.getvalue()


def _line(r: Row) -> str:
    extra = f" [{r.gravite}, {r.balise}]" if r.gravite else ""
    return f"- `{r.code}` **{r.statut}** : {r.libelle}{extra}"


def _zone_lines(reg: Registry, pre: str, zone: str) -> list[str]:
    label = reg.nodes.get(f"{pre}.{zone}")
    if label is None:
        return [f"- `{pre}.{zone}` non attribuée (100 codes, `{pre}.{zone}.0.0` à `{pre}.{zone}.9.9`)"]
    out = ["", f"### Zone `{pre}.{zone}` : {label}"]
    for loc in range(10):
        if loc and f"{pre}.{zone}.{loc}" not in reg.nodes:
            out.append(f"- `{pre}.{zone}.{loc}` emplacement non attribué (10 codes, `.{loc}.0` à `.{loc}.9`)")
        elif loc == 0:
            out.append(_line(_row(reg, pre, zone, 0, 0)))
        else:
            out += ["", f"#### Emplacement `{pre}.{zone}.{loc}` : {reg.nodes[f'{pre}.{zone}.{loc}']}"]
            out += [_line(_row(reg, pre, zone, loc, n)) for n in range(10)]
    return out


def render_prefix(reg: Registry, pre: str) -> str:
    lines = [f"# {pre} : {reg.nodes[pre]}", "", "Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.",
             "Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), "
             "**reserve**, **non_attribue**.", "", "## Zones"]
    for zone in ZONES:
        lines += _zone_lines(reg, pre, zone) if zone != RESERVED_ZONE else [
            "", f"### Zone `{pre}.Z` : non classé", _line(_row(reg, pre, "Z", 0, 0)),
            f"- `{pre}.Z.0.1` à `{pre}.Z.9.9` réservés (aucun détail dans la zone Z)"]
    return "\n".join(lines) + "\n"


def _counts(rows: list[Row], pre: str) -> dict[str, int]:
    out: dict[str, int] = {}
    for r in rows:
        if r.code.startswith(pre + "."):
            out[r.statut] = out.get(r.statut, 0) + 1
    return out


def render_index(reg: Registry, rows: list[Row]) -> str:
    lines = ["# Arborescence des codes d'erreur Apex", "",
             "Fichier généré par `scripts/gen_error_codes.py` depuis `registre.txt`. Ne pas modifier.", "",
             "Format `PPP.Z.L.N` : 3 lettres (étape), 1 lettre (zone), 1 chiffre (emplacement), 1 chiffre (nature).",
             "Chaque niveau n'a de sens que dans son parent. `0` = non précisé ; la zone `Z` = non classé.", "",
             "| Préfixe | Libellé | vérifiés | hypothèses | repli | réservés | non attribués |", "|---|---|---|---|---|---|---|"]
    for pre in prefixes(reg):
        c = _counts(rows, pre)
        lines.append(f"| [`{pre}`](arbre/{pre}.md) | {reg.nodes[pre]} | {c.get('verifie', 0)} | "
                     f"{c.get('hypothese', 0)} | {c.get('repli', 0)} | {c.get('reserve', 0)} | "
                     f"{c.get('non_attribue', 0)} |")
    total: dict[str, int] = {}
    for r in rows:
        total[r.statut] = total.get(r.statut, 0) + 1
    lines += ["", f"Total : {len(rows)} combinaisons ; " + ", ".join(f"{k} {v}" for k, v in sorted(total.items())) + ".",
              "La liste complète, une ligne par combinaison, est dans `tous_les_codes.csv`."]
    return "\n".join(lines) + "\n"


def render_all(reg: Registry) -> dict[Path, str]:
    rows = all_rows(reg)
    files = {DIR / "tous_les_codes.csv": render_csv(rows), DIR / "ARBRE.md": render_index(reg, rows)}
    for pre in prefixes(reg):
        files[DIR / "arbre" / f"{pre}.md"] = render_prefix(reg, pre)
    return files


def main(argv: list[str]) -> int:
    errors: list[str] = []
    reg = load(errors)
    if errors:
        print("\n".join(errors))
        print(f"gen_error_codes : ECHEC ({len(errors)} problème(s) dans registre.txt)")
        return 1
    files = render_all(reg)
    if "--check" in argv:
        stale = [str(p.relative_to(ROOT)) for p, text in files.items()
                 if not p.is_file() or p.read_bytes() != text.encode("utf-8")]
        for name in stale:
            print(f"périmé ou absent : {name}")
        print(f"gen_error_codes : {'ECHEC (relancer sans --check)' if stale else 'ok'}")
        return 1 if stale else 0
    for path, text in files.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode("utf-8"))
    print(f"gen_error_codes : {len(files)} fichiers écrits, {len(reg.codes)} codes attribués")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
