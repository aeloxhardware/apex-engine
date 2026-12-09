# Porte de pipeline/bird/skin/paths.py (branche bird_old, 2026-10-28) pour la voie chaleur : imports seulement.
# Derive de S4 Slicer (Joshua Bird, GPL-3.0, https://github.com/jyjblrd/S4_Slicer).
# Porte de research/S4_Slicer/skin_paths.py (2026-10-07) : calcul copie TEL QUEL, main() devenu
# trace() (entrees/sorties en memoire). Voie Bird d'Apex, derive de S4 Slicer (Joshua Bird, GPL-3.0).
"""
P4 (etape 4e) -- trajectoires des couches de lissage non planaire pour TOUTES
les zones d'un modele, a partir de la sortie de P2-bis (_skin_pass<k>.npz).

Par zone :
  - maillage de calcul (surface_paths.ZoneMesh), motif choisi (motif general,
    ou motif par zone), angle des lignes (general ou par zone) ;
  - chaque trajectoire descendue de t/2 sous la surface le long de la normale
    aux sommets (normales des faces de la zone moyennees par l'aire : pas de
    fente ouverte/fermee aux aretes des facettes) -- l'axe du cordon est au
    milieu de la couche d'epaisseur t creusee par P3 ;
  - reechantillonnage (segments <= 0,5 mm, points a moins de 0,05 mm fusionnes),
    normale de surface en chaque point (orientation de la tete pour P5),
    facteur d'extrusion 1 (0 plus tard pour l'ironing) ;
  - controles : distance des points a la surface = t/2 +- 0,05 mm, couverture,
    duree. Une zone en echec est SIGNALEE (erreur gardee), jamais ignoree.
Sortie : loop_<modele>_skin_paths_pass<k>.pkl.

Usage (venv d'Apex) :
  ../../.venv/Scripts/python.exe -u skin_paths.py <modele> <passe> [--pattern=rectilinear]
      [--zone-pattern=12:concentric,40:hilbert] [--line-angle=45] [--zone-angle=12:0]
      [--overlap=0.2] [--thickness=0.2] [--concentric-order=outside_in] [--zones=3,7]
"""
import os
from dataclasses import dataclass
import pickle
import sys
import time
from dataclasses import dataclass

import numpy as np
import trimesh
from scipy.spatial import cKDTree

from element_ardor.skin import surface_paths as sp
from element_ardor.skin._memory import check_memory

MAX_SEGMENT = 0.5          # mm, longueur maximale d'un segment de trajectoire
MIN_SEGMENT = 0.05         # mm, points plus proches fusionnes
DEPTH_TOLERANCE = 0.05     # mm, ecart admis a t/2 sous la surface


def parse_map(text, cast):
    out = {}
    for item in filter(None, (text or "").split(",")):
        z, v = item.split(":")
        out[int(z)] = cast(v)
    return out


def vertex_normals(zm, face_normals):
    """Normale par sommet du maillage de calcul : normales des faces
    d'origine (via zm.parent) ponderees par l'aire des faces raffinees."""
    tri = zm.V[zm.F]
    area = 0.5 * np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    fn = face_normals[zm.parent] * area[:, None]
    vn = np.zeros_like(zm.V)
    for c in range(3):
        np.add.at(vn, zm.F[:, c], fn)
    return vn / np.maximum(np.linalg.norm(vn, axis=1), 1e-12)[:, None]


def resample(path):
    """Segments <= MAX_SEGMENT ; points a moins de MIN_SEGMENT fusionnes."""
    keep = [path[0]]
    for p in path[1:-1]:
        if np.linalg.norm(p - keep[-1]) >= MIN_SEGMENT:
            keep.append(p)
    if len(keep) > 1 and np.linalg.norm(path[-1] - keep[-1]) < MIN_SEGMENT:
        keep[-1] = path[-1]                         # l'extremite reelle est conservee
    else:
        keep.append(path[-1])
    keep = np.asarray(keep)
    out = [keep[:1]]
    for a, b in zip(keep[:-1], keep[1:]):
        n = max(1, int(np.ceil(np.linalg.norm(b - a) / MAX_SEGMENT)))
        out.append(a + np.linspace(0, 1, n + 1)[1:, None] * (b - a))
    return np.vstack(out)


@dataclass(frozen=True)
class ZoneStyle:
    """Reglages de trace d'une zone (entree de `zone_paths`)."""
    pattern: str
    angle: float
    overlap: float
    thickness: float
    order: str
    width: float
    edge_rings: int = 1
    edge_overlap: float = sp.EDGE_OVERLAP
    remedy: str | None = None
    cut_segments: object = None     # (k, 2, 3) coupures entre zones d'une meme surface (`strip_lines`)


AUTO = "auto"
NARROW_INRADIUS = 2.0     # mm : zone plus etroite (distance au bord au plus cela) -> cordons le long du bord


AUTO_INNER = "auto_inner"
_FAR_FROM_EDGE = 1e3          # mm : distance au bord d'une zone sans vrai bord (aucun cordon de bord, aucun rognage)     # motif `auto` d'une zone d'une surface LARGE (`piece_widths`)


def auto_pattern(d_edge, inner: bool = False) -> str:
    """Motif `auto` (limite #100), comme un trancheur plan : une bande etroite (dessus du bastingage, couronne de la
    cheminee) recoit des cordons qui suivent son bord ; des hachures a 45 deg y faisaient des zigzags de quelques
    millimetres. Une zone large, ou toute zone d'une surface large meme decoupee en bandes (collier du toit autour de
    la cheminee, `inner`), recoit des lignes paralleles EN PHASE d'une zone a l'autre : elles se prolongent
    par-dessus la couture au lieu d'en dessiner le contour."""
    if not inner and float(np.max(d_edge)) <= NARROW_INRADIUS:
        return "strip_lines"
    return "aligned_rectilinear"


def zone_cut_segments(skin, faces) -> np.ndarray:
    """Segments (k, 2, 3) du bord des faces `faces` partages avec une face du MEME morceau (`edge_piece`) hors de
    ces faces : coupures creees par le decoupage en bandes ou le rognage, pas des bords de la surface."""
    piece = skin.get("edge_piece")
    if piece is None or not len(faces):
        return np.zeros((0, 2, 3))
    all_f, v = skin["faces"], skin["vertices"]
    mine = np.zeros(len(all_f), bool)
    mine[faces] = True
    near = np.flatnonzero(np.isin(all_f, np.unique(all_f[faces])).any(axis=1) & (piece == piece[faces[0]]))
    e = np.sort(np.concatenate([all_f[near][:, [0, 1]], all_f[near][:, [1, 2]], all_f[near][:, [2, 0]]]), axis=1)
    owner = np.tile(near, 3)
    order = np.lexsort((e[:, 1], e[:, 0]))
    e, owner = e[order], owner[order]
    same = np.flatnonzero(np.all(e[1:] == e[:-1], axis=1))
    a, b = owner[same], owner[same + 1]
    cut = mine[a] != mine[b]
    return v[e[same[cut]]]


def piece_widths(skin) -> dict:
    """Largeur de chaque morceau de surface (`edge_piece` : faces entre aretes vives, toutes zones confondues),
    2 x aire / longueur de son bord EXTERIEUR (plus longue boucle : les trous interieurs, faces non retenues, ne
    comptent pas) : la largeur d'une bande, de l'ordre du rayon pour un disque."""
    from element_ardor.skin.surface_mesh import boundary_loops
    piece, faces, v = skin.get("edge_piece"), skin["faces"], skin["vertices"]
    if piece is None:
        return {}
    out = {}
    for q in np.unique(piece[piece >= 0]):
        sel = np.flatnonzero(piece == q)
        loops = boundary_loops(faces[sel])
        outer = max((float(np.linalg.norm(v[lp] - v[np.roll(lp, -1)], axis=1).sum()) for lp in loops if len(lp) > 2),
                    default=0.0)
        out[int(q)] = 2.0 * float(skin["areas"][sel].sum()) / outer if outer > 0 else np.inf
    return out


def zone_paths(zm, face_normals, style: ZoneStyle):
    """Trajectoires d'une zone. Pour Hilbert : part de surface etiree par le
    depliage ; au-dela de sp.HILBERT_WARN_FRACTION sans remede choisi, la zone
    est tracee telle quelle (A) et un AVERTISSEMENT structure est rendu (choix
    A / B / C expliques, pour l'interface) ; remede B = decoupe, C = grille
    resserree."""
    pattern, angle, overlap, thickness, order = style.pattern, style.angle, style.overlap, style.thickness, style.order
    width, edge_rings, edge_overlap, remedy = style.width, style.edge_rings, style.edge_overlap, style.remedy
    d_edge = zm.distance_to_boundary()
    warning, kw = None, {}
    if pattern in (AUTO, AUTO_INNER):
        pattern = auto_pattern(d_edge, inner=pattern == AUTO_INNER)
    fn = pattern
    if pattern == "strip_lines":                         # cordons le long des vrais bords : pas de cordon de bord
        kw, edge_rings = {"cut_segments": style.cut_segments}, 0
    if pattern == "aligned_rectilinear" and style.cut_segments is not None and len(style.cut_segments):
        d_edge = _real_edge_distance(zm, style.cut_segments, d_edge)
    if pattern == "hilbert":
        uv, frac = sp.hilbert_stretch(zm)
        if remedy == "B":
            fn, kw = sp.hilbert_split, {"piece_rings": edge_rings, "piece_overlap": edge_overlap}
            edge_rings = 0                                  # cordons poses morceau par morceau
        elif remedy == "C":
            fn = sp.hilbert_geodesic
        else:
            kw = {"uv": uv}
            if frac > sp.HILBERT_WARN_FRACTION and remedy != "A":
                warning = {"type": "hilbert_stretch", "stretched_area_fraction": frac,
                           "tolerance": sp.HILBERT_STRETCH_TOLERANCE,
                           "message": (f"Surface trop bombee pour Hilbert : {frac:.0%} de la zone s'etire de "
                                       f"plus de {sp.HILBERT_STRETCH_TOLERANCE:.0%} une fois mise a plat."),
                           "options": sp.HILBERT_OPTIONS, "applied": "A"}
    res = sp.with_edge_ring(zm, fn, width, overlap, edge_rings, edge_overlap, d_edge=d_edge,
                            angle_deg=angle, order=order, **kw)
    return (*_finish(zm, face_normals, res, thickness), d_edge, warning)


def _real_edge_distance(zm, cut_segments, d_edge):
    """Distance aux VRAIS bords de la zone (sans les coutures avec les zones voisines de la meme surface). Le cordon de
    bord ne suit que ces bords, et les lignes en phase vont jusqu'aux coutures, ou celles de la zone voisine les
    prolongent : sur le collier du toit autour de la cheminee d'un Benchy (5 petites zones lissees a des moments
    differents), un cordon de bord le long de chaque couture dessinait un lacis. Zone entierement bordee de coutures :
    ni cordon ni rognage."""
    from element_ardor.skin.surface_patterns import real_boundary_seeds
    seeds, has_cut = real_boundary_seeds(zm, np.asarray(cut_segments, float).reshape(-1, 2, 3))
    if not has_cut:
        return d_edge
    return zm.distance_to_curves(seeds) if seeds else np.full(len(zm.V), _FAR_FROM_EDGE)


def _finish(zm, face_normals, res, thickness):
    vn = vertex_normals(zm, face_normals)
    tree = cKDTree(zm.V)
    paths, normals = [], []
    for p in res.paths:
        if len(p) < 2:
            continue
        p = resample(p)
        n = vn[tree.query(p)[1]]
        paths.append(p - n * thickness / 2)
        normals.append(n)
    return paths, normals


def dedupe_shared_passes(out, width, radius_factor=0.5, min_cos=0.9):
    """Retire d'une zone les morceaux de passe deja deposes par une zone imprimee AVANT elle
    (moment plus petit, puis numero) : meme endroit (< radius_factor * w) et meme normale.
    Mesure (2026-10-06, Squirtle passe 8) : des zones voisines tracent chacune la passe de bord
    de leur frontiere commune (zones 7/10 : ~75 mm a 0,02 mm l'une de l'autre). Rend le nombre
    de points retires. Les morceaux restants plus courts qu'une largeur de buse sont abandonnes."""
    order = sorted((z for z, e in out.items() if e.get("paths")), key=lambda z: (out[z]["moment"], z))
    done_pts, done_nrm, removed = [], [], 0
    for z in order:
        e = out[z]
        if done_pts:
            tree = cKDTree(np.vstack(done_pts))
            allnrm = np.vstack(done_nrm)
            paths, normals, ext = [], [], []
            for p, n, x in zip(e["paths"], e["normals"], e["extrusion"]):
                p, n = np.asarray(p, float), np.asarray(n, float)
                dist, j = tree.query(p)
                dup = (dist < radius_factor * width) & ((n * allnrm[np.minimum(j, len(allnrm) - 1)]).sum(1) > min_cos)
                removed += int(dup.sum())
                if not dup.any():
                    paths.append(p); normals.append(n); ext.append(x)
                    continue
                edges = np.diff(np.concatenate([[1], dup.astype(int), [1]]))
                for a, b in zip(np.flatnonzero(edges == -1), np.flatnonzero(edges == 1)):
                    q = p[a:b]
                    if len(q) >= 2 and np.linalg.norm(np.diff(q, axis=0), axis=1).sum() >= width:
                        paths.append(q); normals.append(n[a:b]); ext.append(x)
            e["paths"], e["normals"], e["extrusion"] = paths, normals, ext
        for p, n in zip(e["paths"], e["normals"]):
            p, n = np.asarray(p, float), np.asarray(n, float)
            q = sp.densify(p)
            # normale du sommet le plus proche pour chaque point densifie
            nn = cKDTree(p).query(q)[1]
            done_pts.append(q); done_nrm.append(n[nn])
    return removed



@dataclass(frozen=True)
class TraceOptions:
    """Reglages de `trace` (memes noms et defauts que les anciens parametres nommes)."""
    pattern: str = "rectilinear"
    zone_pattern: dict | None = None
    line_angle: float = 45.0
    zone_angle: dict | None = None
    overlap: float = 0.2
    thickness: float = 0.2
    order: str = "outside_in"
    only: object = None
    edge_rings: int = 1
    edge_overlap: float = sp.EDGE_OVERLAP
    remedy: str | None = None
    zone_remedy: dict | None = None
    dedupe: bool = True


@dataclass
class _TraceOptions:
    overlap: float
    thickness: float
    order: str
    width: float
    edge_rings: int
    edge_overlap: float


def _zone_cache_key(skin, faces, normals, settings: tuple) -> str:
    """Empreinte de TOUT ce que le calcul d'une zone lit (indices et coordonnees de ses sommets, normales,
    aires, parametres)."""
    import hashlib
    h = hashlib.sha256()
    zf = skin["faces"][faces]
    for arr in (zf, skin["vertices"][zf], normals[faces], skin["areas"][faces]):
        h.update(np.ascontiguousarray(arr).tobytes())
    h.update(repr(settings).encode())
    return h.hexdigest()


def _trace_zone(entry: dict, skin, faces, normals, pattern, angle, remedy, opts: _TraceOptions) -> None:
    """Trace une zone dans `entry` ; une erreur est signalee dans `entry["error"]`, jamais ignoree."""
    thickness, width = opts.thickness, opts.width
    try:
        zm = sp.ZoneMesh(skin["vertices"], skin["faces"][faces])
        cuts = zone_cut_segments(skin, faces) if pattern in (AUTO, AUTO_INNER, "strip_lines") else None
        paths, pnormals, _d, warning = zone_paths(
            zm, normals[faces],
            ZoneStyle(pattern, angle, opts.overlap, thickness, opts.order, width, opts.edge_rings, opts.edge_overlap,
                      remedy, cuts))
        if warning:
            entry["warning"] = warning
        entry.update(paths=paths, normals=pnormals, extrusion=[1.0] * len(paths))
        if paths:
            allp = np.vstack(paths)
            sub = trimesh.Trimesh(skin["vertices"], skin["faces"][faces], process=False)
            depth = trimesh.proximity.closest_point(sub, allp)[1]
            entry["depth_ok"] = float((np.abs(depth - thickness / 2) <= DEPTH_TOLERANCE).mean())
            tree = cKDTree(np.vstack([sp.densify(p + n * thickness / 2) for p, n in zip(paths, pnormals)]))
            samples = trimesh.sample.sample_surface(sub, max(200, int(entry["area"] * 20)), seed=0)[0]
            entry["coverage"] = float((tree.query(samples)[0] <= width / 2 + 0.02).mean())
        else:
            entry["depth_ok"] = entry["coverage"] = 0.0
    except Exception as exc:                      # zone signalee, jamais ignoree en silence
        entry.update(paths=[], normals=[], extrusion=[], error=f"{type(exc).__name__}: {exc}")


def trace(skin, options: TraceOptions | None = None, log=False, cache=None):
    """Trajectoires de lissage de toutes les zones (P4), en memoire. `skin` :
    sortie de zones.compute. Rend {zone: entree} (ce que la recherche ecrivait
    dans _skin_paths_pass<k>.pkl, cle "zones").

    `cache` (dict, optionnel) : resultats par zone, cles par une empreinte de TOUT
    ce que le calcul d'une zone lit (indices et coordonnees de ses sommets,
    normales, aires, parametres). La boucle de rognage retrace a chaque tour des
    zones inchangees : elles sont reprises du cache, resultat identique (copie
    profonde, `dedupe_shared_passes` modifiant les entrees ensuite)."""
    o = options or TraceOptions()
    pattern, line_angle, overlap, thickness, order = o.pattern, o.line_angle, o.overlap, o.thickness, o.order
    only, edge_rings, edge_overlap, remedy, dedupe = o.only, o.edge_rings, o.edge_overlap, o.remedy, o.dedupe
    import copy
    general = pattern
    zone_pattern = o.zone_pattern or {}
    zone_angle = o.zone_angle or {}
    zone_remedy = o.zone_remedy or {}
    for name in [general, *zone_pattern.values()]:
        if name not in sp.PATTERNS and name not in (AUTO, AUTO_INNER):
            raise ValueError(f"motif inconnu : {name} (disponibles : {', '.join(sp.PATTERNS)})")
    for r in [remedy, *zone_remedy.values()]:
        if r not in (None, "A", "B", "C"):
            raise ValueError(f"remede Hilbert inconnu : {r} (A, B ou C)")
    normals = skin["normals"]
    width = float(skin["nozzle_width"])
    opts = _TraceOptions(overlap, thickness, order, width, edge_rings, edge_overlap)
    zone, zone_moment = skin["zone"], {z: int(m) for z, m in enumerate(skin["zone_moment"])}
    merges = [tuple(r) for r in skin["zone_merges"]] if "zone_merges" in skin else []
    zones = [z for z in sorted(zone_moment) if (zone == z).any() and (only is None or z in only)]
    out, widths = {}, None
    for z in zones:
        faces = np.flatnonzero(zone == z)
        pattern = zone_pattern.get(z, general)
        if pattern == AUTO and "edge_piece" in skin:
            widths = widths if widths is not None else piece_widths(skin)
            pieces = np.unique(skin["edge_piece"][faces])
            if max(widths.get(int(q), 0.0) for q in pieces) > 2 * NARROW_INRADIUS:
                pattern = AUTO_INNER
        angle = zone_angle.get(z, line_angle)
        entry = {"moment": int(zone_moment[z]), "pattern": pattern, "angle": angle, "faces": faces,
                 "area": float(skin["areas"][faces].sum()), "thickness": thickness, "edge_rings": edge_rings,
                 "merged_from": [int(m[1]) for m in merges if m[0] == z]}
        t0 = time.time()
        zone_remedy_z = zone_remedy.get(z, remedy)
        key = None
        if cache is not None:
            key = _zone_cache_key(skin, faces, normals, (pattern, angle, overlap, thickness, order, width,
                                                         edge_rings, edge_overlap, zone_remedy_z))
            if key in cache:
                cache["_hits"] = cache.get("_hits", 0) + 1
                entry.update(copy.deepcopy(cache[key]))
                entry["seconds"] = time.time() - t0
                out[z] = entry
                continue
        _trace_zone(entry, skin, faces, normals, pattern, angle, zone_remedy_z, opts)
        entry["seconds"] = time.time() - t0
        out[z] = entry
        if key is not None:
            cache["_misses"] = cache.get("_misses", 0) + 1
            cache[key] = copy.deepcopy({k: entry[k] for k in ("paths", "normals", "extrusion", "warning", "depth_ok",
                                                              "coverage", "error") if k in entry})
        msg = entry.get("error") or (f"{len(entry['paths']):4d} passes, profondeur ok {entry['depth_ok']:6.1%}, "
                                     f"couverture {entry['coverage']:6.1%}")
        if log: print(f"  zone {z:3d} moment {entry['moment']:3d} {entry['area']:7.1f} mm2 {pattern:<20} {msg} "
              f"| {entry['seconds']:.1f} s", flush=True)
        check_memory(f"zone {z}")
    if dedupe:
        removed = dedupe_shared_passes(out, width)
        if log: print(f"passes partagees entre zones retirees : {removed} points")
    return out


def proxy(skin, thickness: float = 0.2, spacing: float = 1.0, max_jump: float = 1.5) -> dict:
    """Substitut de P4 pour la boucle de rognage (2026-11-19) : par zone, un point de la surface par cellule de
    `spacing` mm (centre de la face la plus proche du centre de la cellule), descendu de t/2 le long de sa normale,
    ordonne au plus proche voisin et coupe en polylignes aux sauts de plus de `max_jump` mm. Meme format que
    `trace` (`moment`, `area`, `faces`, `paths`, `normals`, `extrusion`) : P5 y teste la tete aux memes endroits que
    sur les vraies trajectoires echantillonnees tous les 2 mm, sans tracer les motifs a chaque tour (163 s de P4 sur
    le Benchy). Les vraies trajectoires sont tracees une fois, a la fin de la boucle, et verifiees."""
    centres = skin["vertices"][skin["faces"]].mean(axis=1)
    normals = skin["normals"]
    zone = skin["zone"]
    out = {}
    for z, m in enumerate(skin["zone_moment"]):
        faces = np.flatnonzero(zone == z)
        if not len(faces):
            continue
        c = centres[faces]
        cell = np.floor(c / spacing).astype(np.int64)
        _u, group = np.unique(cell, axis=0, return_inverse=True)
        group = group.ravel()
        d = np.linalg.norm(c - (cell + 0.5) * spacing, axis=1)
        order = np.lexsort((d, group))
        first = np.ones(len(order), bool)
        first[1:] = group[order][1:] != group[order][:-1]
        pick = faces[order[first]]
        pts = centres[pick] - normals[pick] * thickness / 2
        nrm = normals[pick]
        seq = _greedy_order(pts)
        pts, nrm = pts[seq], nrm[seq]
        cut = np.flatnonzero(np.linalg.norm(np.diff(pts, axis=0), axis=1) > max_jump) + 1
        paths = [p for p in np.split(pts, cut) if len(p)]
        pnormals = [q for q in np.split(nrm, cut) if len(q)]
        paths = [p if len(p) >= 2 else np.vstack([p, p + 1e-3 * np.cross(q[0], [0.0, 0.0, 1.0] if abs(q[0][2]) < 0.9
                                                                               else [1.0, 0.0, 0.0])])
                 for p, q in zip(paths, pnormals)]
        pnormals = [q if len(q) >= 2 else np.vstack([q, q]) for q in pnormals]
        out[z] = {"moment": int(m), "area": float(skin["areas"][faces].sum()), "faces": faces, "paths": paths,
                  "normals": pnormals, "extrusion": [1.0] * len(paths), "thickness": thickness, "proxy": True}
    return out


def _greedy_order(points: np.ndarray) -> np.ndarray:
    """Ordre au plus proche voisin (depuis le premier point)."""
    n = len(points)
    if n <= 2:
        return np.arange(n)
    tree = cKDTree(points)
    seen = np.zeros(n, bool)
    order = [0]
    seen[0] = True
    for _ in range(n - 1):
        cur = points[order[-1]]
        k = 8
        while True:
            _d, idx = tree.query(cur, k=min(k, n))
            free = [i for i in np.atleast_1d(idx) if not seen[i]]
            if free:
                break
            if k >= n:
                free = [int(np.flatnonzero(~seen)[0])]
                break
            k *= 4
        order.append(int(free[0]))
        seen[free[0]] = True
    return np.asarray(order)
