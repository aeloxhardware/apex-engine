"""
main.py

Orchestrateur : enchaine step1_ingest a step10_adjustment sur un fichier
STL/3MF reel, avec des parametres par defaut raisonnables pour chaque
etape (les memes que ceux deja actes dans chaque `stepN_*.Params`, jamais
reinventes ici).

Ne contient AUCUNE logique metier propre - un simple relais entre les 10
etapes, chacune restant l'unique source de verite pour son propre
comportement. Les exceptions metier (MeshIngestError, SegmentationError,
etc.) ne sont jamais interceptees : elles remontent telles quelles.

Usage CLI :
    python main.py res/test_models/l_shape_overhang.stl --output-glb out.glb

Le `resegmentation_hook` de l'etape 10 est laisse a None ici : l'implementer
reellement demanderait de re-jouer step3->step8 avec exclusion d'angles
(voir CLAUDE.md, "Detail de element_ardor/step10_adjustment.py", limite #23) -
hors perimetre d'un premier passage dont l'objectif est de VOIR le
resultat. Sans hook, toute collision non resolue par reorientation locale
bascule directement en `fallback_support`, un comportement deja explicite
et teste, pas un trou dans le pipeline.
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, field, replace
from typing import Callable, Optional

import numpy as np

from core import preview as _preview, progress as _core_progress, runtime
from core.runtime import RuntimeOptions
from element_ardor.skin import chain as skin_chain
from element_ardor.skin.inject import inject as skin_inject
from core.mesh_types import (
    CollisionReport,
    ColorMap,
    Layer,
    MachineProfile,
    MeshData,
    OverhangMap,
    PrintSchedule,
    RegionDependencyGraph,
    RotationAxisSpec,
    ScalarField,
    Step8Diagnostic,
    SupportCheckReport,
    TetMesh,
    ToolpathMachine,
    TravelRoutingDiagnostic,
)
from element_ardor.step1_ingest import check_fits_platform
from element_ardor.step1_ingest import run as ingest_run
from element_ardor.step1b_junction_detection import detect_junction_zones
from element_ardor.step2_overhang import OverhangParams, run as overhang_run
from element_ardor.step3_segmentation import SegmentationParams, run as segmentation_run
from element_ardor.step4_field_solver import FieldSolverParams, run as field_solver_run
from element_ardor.step5_layers import LayerParams, run as layers_run
from element_ardor.step5b_collision_order import CollisionOrderParams, run as collision_order_run
from element_ardor.step5c_skin_projection import SkinProjectionParams, run as skin_projection_run
from element_ardor.step5d_planar_sections import PlanarSectionParams, run as planar_sections_run
from element_ardor.step5_progress import layers_stage_bounds
from element_ardor.step4_planar import PlanarParams
from element_ardor.step6_toolpath2d import Step6Params, run as toolpath2d_run
from element_ardor.step6_on_layer import stage as on_layer_stage
from element_ardor import step5r_relief, step6r_relief
from element_ardor.step5r_relief import ReliefParams
from element_ardor.step7_scheduling import Step7Params, run as scheduling_run
from element_ardor.step8_machine_toolpath import Step8Params, gradient_direction_field, run as machine_toolpath_run
from element_ardor.step8b_travel_routing import TravelRoutingParams, route_long_travels
from element_ardor.step9b_support_check import SupportCheckParams, run as support_check_run
from element_ardor.step9_collision_sim import CollisionSimParams, run as collision_run
from element_ardor.step10_adjustment import (AdjustmentReport, Step10Params, clamp_head_height, reorient_coupled_tiers,
                                        run as adjustment_run)



def _effective_field_solver_params(params: "PipelineParams"):
    """FieldSolverParams effectifs : `radial_tilt_origin` derive de la machine
    quand `reachable_tilt_from_machine` est actif et que le premier axe est
    couple a la position. Copie : `params` n'est jamais mute. Une machine dont
    un axe est impose par la position ne penche pas la tete vers le centre du
    plateau : l'eventail sous les plafonds (`PlanarParams.lean_deg`) y est
    coupe (limite #97)."""
    from dataclasses import replace as _replace
    fs = params.field_solver
    m = params.machine_profile
    if getattr(m, "position_coupled_axes", None) and fs.planar is not None and fs.planar.lean_deg:
        fs = _replace(fs, planar=_replace(fs.planar, lean_deg=0.0))
    if (params.reachable_tilt_from_machine and fs.radial_tilt_origin is None
            and list(getattr(m, "position_coupled_axes", None) or []) == [0]
            and m.platform_origin is not None):
        return _replace(fs, radial_tilt_origin=np.asarray(m.platform_origin, dtype=float))
    return fs

def _effective_toolpath2d_params(params: "PipelineParams"):
    """Step6Params effectifs : `spiral_axis_origin` (centre de la spirale
    OSCILLATING_SPIRAL) derive de `MachineProfile.platform_origin`, source de
    verite unique de l'axe du plateau. Copie : `params` n'est jamais mute."""
    from dataclasses import replace as _replace
    tp = params.toolpath2d
    origin = params.machine_profile.platform_origin
    if tp.spiral_axis_origin is None and origin is not None:
        return _replace(tp, spiral_axis_origin=tuple(float(x) for x in origin))
    return tp


def check_model_fits_machine(mesh_path: str, machine_profile: MachineProfile) -> None:
    """Refus DES L'ENTREE d'un modele qui ne tient sur le plateau dans aucune
    position (ModelTooLargeError), avant toute tetraedrisation. Placement-
    independant : la position sur le plateau est decidee par l'interface."""
    radius = getattr(machine_profile, "platform_radius", None)
    bv = machine_profile.build_volume
    max_height = None if bv is None else float(np.asarray(bv.max_corner)[2] - np.asarray(bv.min_corner)[2])
    if radius is None and max_height is None:
        return
    import trimesh as _trimesh
    loaded = _trimesh.load(mesh_path, force="mesh")
    check_fits_platform(np.asarray(loaded.vertices), radius, max_height)

from config.machine_profiles import ensure_toolhead  # noqa: E402,F401  (tete du profil : R-020, limite #97)


def _default_machine_profile() -> MachineProfile:
    """Machine par defaut : `res/machines/index.json` designe son profil (donnees, R-030 point 4) ; tete,
    cinematique, limites d'axes et plateau viennent de ce fichier, jamais du code. Tete absente : journal et
    `nozzle_model=None`, step9 degrade en `nozzle_model_checked=False`."""
    from config.machine_profiles import load_machine_profile

    return load_machine_profile()


@dataclass
class PipelineParams:
    """
    Un champ par etape. Chaque valeur par defaut est celle DEJA ACTEE dans
    le `Params` de l'etape correspondante - ce fichier ne reinvente aucun
    defaut, il les expose juste au niveau orchestrateur/CLI.
    """
    resolution: float = 1.5  # partage step1 (densite de tetraedrisation) et FieldSolverParams.resolution
    allow_multi_mesh: bool = True
    # near_platform_resolution/margin calibres sur res/test_models/l_shape_overhang.stl
    # (CLAUDE.md) : l'erreur angulaire pres du plateau (voir field_solver
    # ci-dessous) est une erreur de discretisation FEM, pas de ponderation -
    # un tetraedre P1 assez grand pour s'etendre du contact plateau jusqu'a
    # une zone ou la direction cible a deja beaucoup tourne ne peut
    # representer qu'un seul gradient constant. Raffiner LOCALEMENT
    # (near_platform_resolution=0.5, margin=5.0, via TetGen.add_region -
    # bgmesh/metric teste et ecarte, crash natif reproductible) donne une
    # amelioration angulaire quasi identique a un raffinement global complet
    # (resolution=0.5 : 4.77 deg moyenne) - 4.91 deg moyenne mesuree, pour
    # ~5.4x moins de tetraedres (1677 contre 9088).
    near_platform_resolution: Optional[float] = 0.5
    near_platform_margin: float = 5.0
    # Raffinement local de maillage aux jonctions multi-region (CLAUDE.md
    # limite #47/#48) : generalise near_platform_resolution ci-dessus
    # au-dela du seul cas plateau, corrige la non-monotonie du champ
    # scalaire dans les zones ou plusieurs regions a directions divergentes
    # sont adjacentes (motif festonne dense, mesure sur death.stl). Opt-in,
    # None = DESACTIVE par defaut, meme discipline que near_platform_resolution
    # (qui lui est actif par defaut - la difference est deliberee : ce
    # mecanisme ajoute une passe legere supplementaire de step1+2+3 avant la
    # vraie tetraedrisation, cout non nul meme minime, jamais impose par
    # defaut sans mesure prealable sur le modele de l'appelant).
    junction_refinement_resolution: Optional[float] = None
    junction_refinement_angle_deg: float = 30.0
    junction_refinement_margin: float = 3.0
    # Pose le modele sur le plateau (translation en z seule, min(z) -> 0) a
    # l'ingestion : le plateau de la machine est a z = 0 et l'export refuse
    # une pointe sous 0. Voir step1_ingest.run(place_on_platform=...).
    # ACTIVE par defaut (2026-10-13) : mesure sur les 4 modeles de
    # res/test_models/ (out/measure_placed_2026-10-13.jsonl) - l_shape et
    # l-triple deja a z = 0 (identiques au bit), death (min z = 51,4 mm)
    # 0,22 -> 0,21 % de matiere sans appui, turkish (30,3 mm) 0,17 -> 0,19 %,
    # collisions de la tete 118 -> 116 et 1406 -> 1431, 0 collision plateau.
    # Sans pose, death et turkish flottaient au-dessus du plateau : collision
    # plateau jamais exercee, et un G-code qui demarre en l'air.
    place_on_platform: bool = True
    # Mailleur volumique de l'etape 1 : "tetgen" (defaut, reference) ou "tetranet" (reseau BCC,
    # nombre d'enroulement : tolere trous et faces retournees, pas de reparation). TetraNet
    # reste opt-in tant qu'il n'est pas mesure sur les quatre modeles (tetranet/docs/RAPPORT.md).
    # Sans noyau natif, ou avec des zones de jonction, le moteur retombe sur TetGen.
    mesher: str = "tetgen"
    tetranet_refuse_ratio: float = 0.05   # points ambigus / sommets de la bande : au-dela, modele refuse
    tetranet_feature_angle_deg: float = 0.0   # > 0 : aretes vives protegees (angle entre normales ; ex. 30), piste C
    overhang: OverhangParams = field(default_factory=OverhangParams)
    segmentation: SegmentationParams = field(default_factory=SegmentationParams)
    # Voie unique : champ = distance au plateau par la methode de la chaleur, flux
    # projete sur les inclinaisons atteignables, couches ordonnees par isovaleur.
    # Couches PLANES partout ou l'impression plane suffit (`element_ardor/step4_planar.py`, 2026-11-19) : la direction
    # de la chaleur n'est gardee qu'autour des surplombs qu'un trancheur classique ne sait pas imprimer, avec une rampe
    # douce. Mesure (natif, TetraNet, temps de chaleur 300 000) : Benchy droit 240 couches planes a 0,023 mm pres
    # (0 % avant) ; matiere sans appui (etape 9b) death 3,23 -> 1,72 %, turkish 0,36 -> 0,10 %, l_shape 6,39 ->
    # 6,79 %, l-triple 6,25 -> 6,32 % ; collisions toutes resolues (0 restante) sur les quatre.
    field_solver: FieldSolverParams = field(default_factory=lambda: FieldSolverParams(planar=PlanarParams()))
    layers: LayerParams = field(default_factory=lambda: LayerParams())
    # out_of_plane_interpolation_power active par defaut ici (defaut de la
    # dataclass = None/desactive), meme precedent que field_solver ci-dessus
    # qui force direction_blend_radius=10.0 : sans lui, les points generes par
    # shapely (parois n>=1, infill) restent colles au plan local MOYEN de la
    # couche et peuvent tomber HORS du solide la ou la couche est fortement
    # non plane. Mesure sur res/test_models/l-triple-axis-overhanged-shape.stl :
    # 74 points debordants (max 0.390 mm) sans interpolation, contre 0
    # (max 0.002 mm) avec power=2.0 - power=1.0 laisse 20 points, power=3.0
    # en laisse 1, d'ou ce choix. Le contour n=0 n'est jamais concerne : ses
    # offsets restent exacts (limite #31).
    # split_rings_into_runs actif par defaut EN PLUS de
    # out_of_plane_interpolation_power (dont il depend - sans interpolation,
    # les anneaux generes sont deja plats et ne produisent qu'un troncon).
    # Corrige la cause racine mesuree du residu du mecanisme 2 (step5,
    # reordonnancement de COUCHES ENTIERES) : 70% des defauts d'ordre
    # restants sur death.stl etaient INTRA-anneau (deux sommets consecutifs
    # d'une meme paroi sur une couche courbe), hors de portee de step5 - voir
    # element_ardor/step6_toolpath2d.py Decision 5. L'ORDRE des troncons entre eux
    # n'est PAS decide (aucun mecanisme actif actuellement) : une tentative de
    # tri par altitude locale a ete mesuree et s'est averee une regression
    # (voir historique de session) - retiree, pas reintroduite sans nouvelle
    # mesure positive.
    # continuous_rings (2026-10-01) : le decoupage en troncons laissait le
    # segment de jonction NON extrude (7,7 % de la longueur deposee sur death,
    # 15,7 % sur l_shape : des trous dans les parois), et le contour n=0 sans
    # son segment de fermeture. Mesure step9b sur les 4 modeles : death -15 %,
    # turkish -2,6 %, l-triple +0,8 %, l_shape +3 % ; active comme correction
    # d'un defaut physique (CLAUDE.md, limite #65).
    toolpath2d: Step6Params = field(
        default_factory=lambda: Step6Params(
            out_of_plane_interpolation_power=2.0, split_rings_into_runs=True, continuous_rings=True,
            run_split_min_amplitude=0.05,
            # Seuls les anneaux de plus de 20 deg sont decoupes en troncons montants (2026-11-25, limite #92) : death,
            # rétractions 10 439 -> 7 134, longueur deposee sans appui 2 097 -> 2 110 mm.
            run_split_min_slope_deg=20.0,
            # Lignes pleines des couches courbes redecoupees a 1 mm avant d'en interpoler l'altitude (2026-11-25).
            solid_line_resample=1.0,
            # Couches pleines (`element_ardor/step6_solid.py`, 2026-11-18) : 4 sous chaque dessus, 3 sur chaque
            # dessous. Sans elles, le remplissage a 20 % etait a nu sur toute surface (pont, toit, fond du Benchy).
            solid_top_layers=4, solid_bottom_layers=3,
            # Cordons de remplissage de moins de 2 buses retires (pates sur le bastingage du Benchy, 2026-11-24).
            min_fill_length=0.8,
        )
    )
    scheduling: Step7Params = field(default_factory=Step7Params)
    color_map: Optional[ColorMap] = None
    machine_toolpath: Step8Params = field(default_factory=Step8Params)
    # path_sampling_step/safety_margin n'ont PAS de defaut dans
    # CollisionSimParams (step9) - l'orchestrateur doit choisir une valeur
    # raisonnable plutot que de laisser l'appelant en decouvrir l'absence.
    collision: CollisionSimParams = field(
        # fast_kdtree (limite #62) : mesure contre l'exact sur les 4 modeles le
        # 2026-10-01 (l-triple et l_shape entiers, turkish et death par
        # echantillon) : 0 faux positif, 0 faux negatif, ecart <= 0,087 mm ;
        # death 16 s au lieu de plusieurs heures.
        default_factory=lambda: CollisionSimParams(path_sampling_step=2.0, safety_margin=1.0, fast_kdtree=True,
                                       printed_part_margin=-0.15)
    )
    adjustment: Step10Params = field(default_factory=Step10Params)
    # Borne de l'angle de tete selon la hauteur au-dessus du plateau, AVANT
    # step9 (CLAUDE.md limite #62, step10.clamp_head_height). ACTIVE (2026-11-25, limite #93, decision de
    # l'utilisateur : plateau infini, rien ne passe dessous) : death, tete au plus bas -27,5 -> 0,96 mm, l_shape et
    # l-triple au-dessus de 0,95 mm ; matiere sans appui et temps d'impression inchanges sur les quatre modeles.
    height_clamp: bool = True
    # Reorientation par paliers des points en contact, machine a axe couple
    # (limite #62, step10.reorient_coupled_tiers), APRES step9 et avant
    # step10.run ; step9 est rejoue apres chaque tour. Opt-in (None).
    coupled_reorientation_tiers: Optional[tuple[float, ...]] = None      # ex. (45.0, 90.0, 181.0)
    coupled_reorientation_rounds: int = 3
    machine_profile: MachineProfile = field(default_factory=_default_machine_profile)
    # Routage des trajets a vide longs (limite #46) : palliatif lift-and-traverse valide par collision, PAS un
    # vrai path-planning 3D (step8b_travel_routing.py). Opt-in (None = desactive).
    travel_routing: Optional[TravelRoutingParams] = None
    # step5b (2026-10-01) : ordre des couches contraint par la tete - la
    # couche sur laquelle la tete toucherait une autre passe avant elle.
    # ACTIVE par defaut (CLAUDE.md, limite #67) : collisions de la vraie tete
    # death 41,6 -> 1,2 %, turkish 53,6 -> 0,6 % ; matiere sans appui turkish
    # 0,70 -> 0,25 % mais death 0,227 -> 0,311 % (A VALIDER par l'utilisateur) ;
    # l_shape et l-triple inchanges. None = ordre de step5 seul.
    collision_order: Optional[CollisionOrderParams] = None  # step5b inadapte au champ de la chaleur (limite #79)
    # Verification du support de depot sur la trajectoire machine reelle
    # (voir element_ardor/step9b_support_check.py) : quelle matiere est extrudee
    # sans rien de deja imprime en dessous, et s'agit-il d'un defaut d'ORDRE
    # (le support existe, depose trop tard) ou d'un surplomb REEL.
    # Opt-in (None = desactive) : cout non nul, jamais impose sans activation explicite.
    support_check: Optional[SupportCheckParams] = None
    # Directions cibles de step4 projetees sur les inclinaisons ATTEIGNABLES quand le premier axe est couple a
    # la position (limites #59, #64 ; mesure sur les 4 modeles). Sans effet si C est libre.
    reachable_tilt_from_machine: bool = True
    # Lissage non-planaire (voie chaleur) : `None` = desactive (defaut). Zones accessibles, creusement du corps sous
    # la peau, trajectoires de surface et ordre (element_ardor/skin/, chantier du 2026-10-28). Mesure sur les quatre
    # modeles et le Benchy (XYZAB, limite #99 : 0 collision non resolue, tranchage x2 a x5,4) ; l'interface l'envoie
    # par defaut depuis le 2026-12-02, le moteur seul (bibliotheque, tests) reste sans lissage.
    skin: Optional[skin_chain.SkinParams] = None
    # Relief facon Element Aeolis sur les couches de la chaleur (limite #103, decision de l'utilisateur du 2026-12-08) :
    # une peau de couches paralleles a chaque dessus, les couches ecrasees dessous non imprimees, le debit regle par
    # l'epaisseur reelle. Remplace le lissage : `skin` est ignore quand un relief est construit (machine a portee de
    # buse connue, `nozzle_length`, et au moins un dessus suivi). None = desactive (defaut, contrat 19) : actif par
    # defaut au contrat 18, retire le 2026-12-08 apres l'apercu de l'utilisateur (anneaux sur le toit de la cabine,
    # parois en zigzag aux bords des dessus, limite #103).
    relief: Optional[ReliefParams] = None
    # Coque ramenee sur la surface d'origine (step5c, R-030 point 8, palliatif PAL-006 de la limite #86) : ACTIVE par
    # defaut depuis le contrat 4 (2026-11-17 : contours de death p99 0,294 -> 0,017 mm avec TetraNet, 0,032 -> 0,001
    # avec TetGen, 0 a +11 % de duree, tetranet/docs/RAPPORT.md). None = desactive.
    skin_projection: Optional[SkinProjectionParams] = field(default_factory=SkinProjectionParams)
    # etape 5d (2026-11-19) : contours exacts des couches planes, recoupes dans le STL (limite #89). None : contours de
    # l'isosurface (et de l'etape 5c) seulement.
    planar_sections: Optional[PlanarSectionParams] = field(default_factory=PlanarSectionParams)
    # Options d'execution (natif, GPU, TetGen, fils) : plus aucune variable d'environnement (R-030 point 3).
    runtime: RuntimeOptions = field(default_factory=runtime.options)


@dataclass
class PipelineResult:
    """
    Tout ce que le pipeline a produit, etape par etape - pour qu'un export
    de visualisation (ou un futur appelant UI) n'ait pas besoin de
    re-derouler le pipeline pour retrouver une sortie intermediaire.
    """
    mesh_data: MeshData
    tet_mesh: TetMesh
    overhang_map: OverhangMap
    region_dependency_graph: RegionDependencyGraph
    scalar_field: ScalarField
    layers: list[Layer]                       # sortie step6 (avant recoloration/decoupage step7)
    colored_layers: list[Layer]                # sortie step7 (ce que step8 a reellement consomme)
    schedule: PrintSchedule
    toolpath: ToolpathMachine                  # AVANT ajustement step10 (mais APRES routage des trajets a vide, si actif)
    step8_diagnostics: list[Step8Diagnostic]
    travel_routing_diagnostics: list[TravelRoutingDiagnostic]
    support_check_report: SupportCheckReport
    collision_report: CollisionReport
    adjusted_toolpath: ToolpathMachine
    adjustment_report: AdjustmentReport
    ingest_report: Optional[object] = None    # IngestReport de step1 (placement_offset_z, platform_z_used...)
    relief: Optional[object] = None           # step5r_relief.ReliefLayers (limite #103), None sans relief


# Export G-code controle : `file_io/gcode_checked.py` (adresse publique gardee ici, slice_cli et scripts).
from file_io.gcode_checked import export_gcode_checked  # noqa: E402,F401


# Etapes du chemin par defaut, telles que l'interface les affiche (apex/integration/RULES.md,
# §5.3, contrat C3) : (slug, libelle). La liste vient d'ici, l'interface ne l'invente pas.
# `export` n'est pas une etape de `run_pipeline` : c'est `slice_cli` qui l'ajoute.
PIPELINE_STEPS: tuple[tuple[str, str], ...] = (
    ("import", "Import du modele"),
    ("tetrahedralization", "Tetraedralisation du maillage triangule"),
    ("overhang", "Detection des surplombs"),
    ("segmentation", "Segmentation en regions"),
    ("field", "Calcul du champ de couches"),
    ("layers", "Extraction des couches courbes"),
    ("toolpath2d", "Parois et remplissage"),
    ("scheduling", "Ordonnancement"),
    ("machine_toolpath", "Trajectoire machine"),
    ("collision", "Simulation de collision"),
    ("adjustment", "Ajustement des collisions"),
)


def _make_stage(progress: Optional[Callable[[str, float], None]]):
    _current: list = [None]

    def _stage(slug: Optional[str]) -> None:
        """Termine l'etape en cours (1.0) puis ouvre `slug` (0.0) ; `None` termine seulement."""
        _core_progress.end()
        if progress is None:
            return
        if _current[0] is not None:
            progress(_current[0], 1.0)
        _current[0] = slug
        if slug is not None:
            progress(slug, 0.0)
            # fractions intermediaires reelles des boucles de l'etape (R-017, core/progress.py)
            _core_progress.begin(lambda fraction, _slug=slug: progress(_slug, fraction))

    return _stage, _current


def _detect_junction_zones(mesh_path: str, params: PipelineParams):
    """Passe LEGERE, jetable : mesh + step2 + step3 seulement (limite #47/#48), avant la vraie tetraedrisation."""
    print(f"[main] Passe legere - detection des zones de jonction : {mesh_path}")
    light_mesh_data, light_tet_mesh, light_ingest_report = ingest_run(
        mesh_path, resolution=params.resolution, allow_multi_mesh=params.allow_multi_mesh,
        place_on_platform=params.place_on_platform,
        mesher=params.mesher,
        tetranet_refuse_ratio=params.tetranet_refuse_ratio,
        tetranet_feature_angle_deg=params.tetranet_feature_angle_deg,
    )
    light_overhang_map = overhang_run(light_mesh_data, params.overhang)
    light_segmentation_params = (
        replace(params.segmentation, platform_z=light_ingest_report.platform_z_used)
        if params.segmentation.platform_z is None
        else params.segmentation
    )
    light_region_graph = segmentation_run(
        light_mesh_data, light_overhang_map, light_segmentation_params, light_tet_mesh
    )
    junction_zones = detect_junction_zones(
        light_mesh_data, light_region_graph, params.junction_refinement_angle_deg,
        params.junction_refinement_margin,
    )
    print(f"[main]   {len(junction_zones)} zone(s) de jonction detectee(s)")
    return junction_zones


def _ingest_stage(mesh_path: str, params: PipelineParams, junction_zones, progress, stage, current):
    """Etape 1 (R-022 : « import » passe a « tetrahedralization » quand le maillage de surface est pret)."""
    stage("import")
    _core_progress.set_stage_switcher(
        (lambda slug: stage(slug) if current[0] == "import" else None) if progress is not None else None)
    print(f"[main] Etape 1/10 - ingestion : {mesh_path}")
    mesh_data, tet_mesh, ingest_report = ingest_run(
        mesh_path,
        resolution=params.resolution,
        allow_multi_mesh=params.allow_multi_mesh,
        near_platform_resolution=params.near_platform_resolution,
        near_platform_margin=params.near_platform_margin,
        junction_zones=junction_zones,
        junction_refinement_resolution=params.junction_refinement_resolution,
        place_on_platform=params.place_on_platform,
        mesher=params.mesher,
        tetranet_refuse_ratio=params.tetranet_refuse_ratio,
        tetranet_feature_angle_deg=params.tetranet_feature_angle_deg,
    )
    _core_progress.set_stage_switcher(None)
    if current[0] == "import":      # jamais bascule (chemin sans jalon) : l'etape existe quand meme, de 0 a 1
        stage("tetrahedralization")
    _preview.publish_tet_mesh(tet_mesh)   # apercu anime cote interface (no-op hors du CLI)
    print(
        f"[main]   watertight avant/apres reparation : "
        f"{ingest_report.was_watertight_initially}/{ingest_report.is_watertight_after_repair}, "
        f"{ingest_report.tetrahedra_generated} tetraedres"
    )
    return mesh_data, tet_mesh, ingest_report


def _layers_stage(params: PipelineParams, tet_mesh, mesh_data, scalar_field, region_dependency_graph):
    """Etape 5 (+ relief facon Aeolis, + ordre contraint par la tete). Retourne `(layers, relief)`."""
    print("[main] Etape 5/10 - extraction des couches courbes")
    # La barre est partagee entre les phases effectivement actives (element_ardor/step5_progress.py)
    bounds = layers_stage_bounds(params.skin_projection, params.planar_sections, params.collision_order,
                                 runtime.options().native)
    with _core_progress.phase(*bounds["extract"]):
        relief = None if params.relief is None else step5r_relief.stage(
            params.relief, tet_mesh, mesh_data, scalar_field, params.layers, params.machine_profile)
        layers = layers_run(tet_mesh, mesh_data, scalar_field, region_dependency_graph, params.layers, relief=relief)
    if params.skin_projection is not None:
        with _core_progress.phase(*bounds["skin"]):
            layers, _ = skin_projection_run(layers, mesh_data, params.skin_projection)
    if params.planar_sections is not None:
        with _core_progress.phase(*bounds["planar"]):
            layers, sections = planar_sections_run(layers, mesh_data, tet_mesh, scalar_field, params.planar_sections,
                                                   relief=relief)
        print(f"[main]   couches planes recoupees dans le STL : {sections.planar_layers}, boucles remplacees "
              f"{sections.replaced_loops}, gardees {sections.kept_loops}")
    if params.collision_order is not None:
        with _core_progress.phase(*bounds["order"]):
            layers, order_report = collision_order_run(layers, params.machine_profile, params.collision_order)
        print(f"[main]   ordre contraint par la tete : {order_report.constraints} contrainte(s), "
              f"{order_report.moved_layers} couche(s) deplacee(s), {order_report.cycle_breaks} violee(s)")
    print(f"[main]   {len(layers)} couche(s)")
    return layers, relief


def _toolpath2d_stage(params: PipelineParams, tet_mesh, scalar_field, layers, mesh_data, overhang_map, relief):
    """Etape 6 (+ 6r : couches du relief). Retourne `(layers, skin_result)`."""
    print("[main] Etape 6/10 - remplissage 2D par couche")
    skin_result = None
    if relief is not None:         # zone ecrasee retiree du contour avant l'etape 6, comme chez Aeolis
        layers, cropped = step6r_relief.crop(layers, relief, _effective_toolpath2d_params(params).nozzle_width)
        print(f"[main]   relief : zone ecrasee retiree de {cropped} couche(s) avant l'etape 6")
    # avec le relief, le lissage n'est plus qu'un DERNIER RECOURS : sur les seuls dessus que le relief n'epouse pas
    only_near = None if relief is None else (relief.fallback, step5r_relief.FALLBACK_RADIUS)
    if params.skin is not None and relief is not None and not len(relief.fallback):
        print("[main]   lissage ignore : le relief facon Aeolis epouse tous les dessus (limite #103)")
    if params.skin is not None and (relief is None or len(relief.fallback)):
        # lissage non-planaire (opt-in) : zones, creusement du corps, trajectoires de surface et ordre sont calcules
        # ici, l'etape 6 y est jouee sur les couches creusees ; les passes de lissage sont inserees apres l'etape 8
        skin_result = skin_chain.run(
            skin_chain.SkinInputs(tet_mesh, scalar_field, layers, mesh_data, overhang_map,
                                  _effective_toolpath2d_params(params),
                                  params.field_solver.planar.conform if params.field_solver.planar else None,
                                  only_near),
            params.machine_profile, params.collision, params.skin)
        layers = skin_result.layers
        print(f"[main]   lissage non-planaire{'' if relief is None else ' (dernier recours du relief)'} : "
              f"{len([z for z in skin_result.paths if z not in skin_result.excluded_zones])}"
              f" zone(s) gardee(s), {len(skin_result.excluded_zones)} retiree(s), propre={skin_result.clean}")
    else:
        layers = toolpath2d_run(layers, mesh_data, overhang_map, _effective_toolpath2d_params(params))
    if relief is not None:         # pose sur la couche avec relief (toutes si `on_layer`), ecrasement et debit
        return step6r_relief.stage(layers, tet_mesh, scalar_field, relief, params.toolpath2d.on_layer), skin_result
    layers = on_layer_stage(layers, tet_mesh, scalar_field) if params.toolpath2d.on_layer else layers
    return layers, skin_result


def _machine_toolpath_stage(params: PipelineParams, tet_mesh, scalar_field, colored_layers, schedule, skin_result):
    """Etape 8 (+ insertion des passes de lissage). Retourne `(toolpath, step8_diagnostics)`."""
    print("[main] Etape 8/10 - trajectoire machine (resolution IK)")
    toolpath, step8_diagnostics = machine_toolpath_run(
        colored_layers, schedule, params.machine_profile, params.machine_toolpath,
        direction_field=(gradient_direction_field(tet_mesh, scalar_field,
                                                  nodal=params.machine_toolpath.per_point_normal_nodal)
                         if params.machine_toolpath.per_point_normal else None),
    )
    print(
        f"[main]   {len(toolpath.points)} point(s) de trajectoire, "
        f"{len(step8_diagnostics)} orientation(s) inatteignable(s)"
    )
    if skin_result is not None:
        toolpath, _old_to_new = skin_inject(toolpath, skin_result.layers, skin_result.print_order["passes"],
                                            params.machine_toolpath.default_feedrate)
        step8_diagnostics = [replace(d, point_index=int(_old_to_new[d.point_index])) for d in step8_diagnostics]
        print(f"[main]   {len(toolpath.points)} point(s) apres insertion du lissage")
    return toolpath, step8_diagnostics


def _post_toolpath_stages(params: PipelineParams, toolpath, ingest_report):
    """Etapes 8b (routage des trajets a vide), 8c (support de depot) et borne de hauteur de tete.
    Retourne `(toolpath, travel_routing_diagnostics, support_check_report)`."""
    travel_routing_diagnostics: list[TravelRoutingDiagnostic] = []
    if params.travel_routing is not None:
        # Palliatif limite #46 : lift-and-traverse, PAS un vrai path-planning 3D (step8b_travel_routing.py)
        print("[main] Etape 8b/10 - routage des trajets a vide longs")
        toolpath, travel_routing_diagnostics = route_long_travels(
            toolpath, params.machine_profile, params.collision, params.travel_routing
        )
        print(
            f"[main]   {len(toolpath.points)} point(s) de trajectoire apres routage, "
            f"{len(travel_routing_diagnostics)} trajet(s) encore en collision apres routage"
        )

    support_check_report = SupportCheckReport(checked=False)
    if params.support_check is not None:
        # Place APRES step8b (la trajectoire routee est celle reellement executee) et AVANT step9 :
        # ne depend ni du CollisionReport ni de step10, qui ne modifie jamais `position`.
        print("[main] Etape 8c/10 - verification du support de depot")
        support_check_report = support_check_run(
            toolpath,
            params.machine_profile,
            params.layers.layer_height_base,
            ingest_report.platform_z_used,
            params.support_check,
        )
        print(
            f"[main]   {len(support_check_report.events)} depot(s) sans support "
            f"({support_check_report.unsupported_fraction:.2%} de la matiere extrudee) : "
            f"{support_check_report.ordering_defect_count} defaut(s) d'ordre, "
            f"{support_check_report.true_overhang_count} surplomb(s) reel(s)"
        )

    if params.height_clamp:
        toolpath, clamped, _deviations = clamp_head_height(toolpath, params.machine_profile, params.collision)
        print(f"[main]   borne de l'angle de tete selon la hauteur : {clamped} point(s) ramene(s)")
    return toolpath, travel_routing_diagnostics, support_check_report


def _collision_stage(params: PipelineParams, toolpath):
    """Etape 9 (+ reorientation par paliers). Retourne `(toolpath, collision_report)`."""
    print("[main] Etape 9/10 - simulation de collision")
    with _core_progress.phase(0.0, 0.8):
        collision_report = collision_run(toolpath, params.machine_profile, params.collision)
    print(
        f"[main]   {len(collision_report.events)} collision(s) detectee(s) "
        f"(nozzle_model_checked={collision_report.nozzle_model_checked}, "
        f"chuck_checked={collision_report.chuck_checked})"
    )
    if params.coupled_reorientation_tiers and collision_report.events:
        for _round in range(params.coupled_reorientation_rounds):
            contacts = sorted({e.point_index for e in collision_report.events})
            toolpath, reorient_log = reorient_coupled_tiers(
                toolpath, contacts, params.machine_profile, params.collision,
                tiers_deg=tuple(params.coupled_reorientation_tiers),
            )
            collision_report = collision_run(toolpath, params.machine_profile, params.collision)
            print(f"[main]   reorientation par paliers : {sum(1 for _i, b, _t in reorient_log if b is not None)}"
                  f"/{len(contacts)} point(s) resolu(s) ; {len(collision_report.events)} collision(s) restante(s)")
            if not collision_report.events:
                break
            if not any(found is not None for _i, found, _t in reorient_log):
                break   # aucun point resolu : trajectoire inchangee, le tour suivant serait identique
    return toolpath, collision_report


def _analysis_stages(params: PipelineParams, mesh_data, tet_mesh, ingest_report, stage):
    """Etapes 2 (surplombs), 3 (segmentation) et 4 (champ scalaire)."""
    stage("overhang")
    print("[main] Etape 2/10 - detection des surplombs")
    overhang_map = overhang_run(mesh_data, params.overhang)
    print(f"[main]   {int(np.sum(overhang_map.is_overhang))} faces en surplomb sur {mesh_data.face_count}")

    stage("segmentation")
    print("[main] Etape 3/10 - segmentation en regions")
    # platform_z resolu par step1 propage a step3 (sauf valeur explicite de l'appelant)
    segmentation_params = (
        replace(params.segmentation, platform_z=ingest_report.platform_z_used)
        if params.segmentation.platform_z is None
        else params.segmentation
    )
    region_dependency_graph = segmentation_run(mesh_data, overhang_map, segmentation_params)
    print(f"[main]   {len(region_dependency_graph.regions)} region(s)")

    stage("field")
    print("[main] Etape 4/10 - resolution du champ scalaire")
    _fs_params = _effective_field_solver_params(params)
    scalar_field = field_solver_run(tet_mesh, mesh_data, overhang_map, region_dependency_graph, _fs_params)
    _preview.publish_field(tet_mesh, scalar_field)   # apercu cote interface (no-op hors du CLI)
    return overhang_map, region_dependency_graph, scalar_field


def _adjustment_stage(params: PipelineParams, toolpath, collision_report, step8_diagnostics):
    """Etape 10. Retourne `(adjusted_toolpath, adjustment_report)`."""
    print("[main] Etape 10/10 - ajustement")
    adjusted_toolpath, adjustment_report = adjustment_run(
        toolpath,
        collision_report,
        params.machine_profile,
        params.collision,
        params.adjustment,
        step8_diagnostics=step8_diagnostics,
        resegmentation_hook=None,
    )
    print(
        f"[main]   converged={adjustment_report.converged}, "
        f"{len(adjustment_report.entries)} ajustement(s), "
        f"{len(adjustment_report.unresolved_collisions)} collision(s) non resolue(s)"
    )
    return adjusted_toolpath, adjustment_report


def run_pipeline(mesh_path: str, params: PipelineParams,
                 progress: Optional[Callable[[str, float], None]] = None,
                 substep: Optional[Callable[[str, str, float], None]] = None) -> PipelineResult:
    """Un run = ses options (`params.runtime`) et son etat ; voir `_run_pipeline` pour le detail.
    `substep(slug, sous_etape, fraction)` : avancement reel des sous-etapes d'une etape (TetraNet : « prepare »,
    « tetrahedralize », « verify » dans « tetrahedralization ») ; independant de `progress`."""
    with runtime.use(params.runtime):
        return _run_pipeline(mesh_path, params, progress, substep)


def _run_pipeline(mesh_path: str, params: PipelineParams,
                  progress: Optional[Callable[[str, float], None]] = None,
                  substep: Optional[Callable[[str, str, float], None]] = None) -> PipelineResult:
    """Enchaine step1 a step10. step4/5/7 recoivent `mesh_data`/`tet_mesh` de step1 directement ; step8
    consomme `colored_layers` de step7 ; step9 et step10 partagent `machine_profile` et `params.collision`.

    `progress(slug, fraction)` : appele a 0.0 et 1.0 pour chaque etape de `PIPELINE_STEPS` (jamais sur une
    estimation de duree) ; les boucles des etapes emettent des fractions intermediaires (R-017).

    Ne catch aucune exception metier : elles remontent telles quelles a l'appelant.
    """
    ensure_toolhead(params.machine_profile)
    check_model_fits_machine(mesh_path, params.machine_profile)
    _core_progress.set_stage_switcher(None)   # jamais un rappel laisse par une execution interrompue
    _stage, _current = _make_stage(progress)
    _core_progress.set_substep_sink(
        (lambda sub, fraction: substep(_current[0], sub, fraction)) if substep is not None else None)

    junction_zones = None
    if params.junction_refinement_resolution is not None:
        junction_zones = _detect_junction_zones(mesh_path, params)

    mesh_data, tet_mesh, ingest_report = _ingest_stage(mesh_path, params, junction_zones, progress, _stage, _current)

    overhang_map, region_dependency_graph, scalar_field = _analysis_stages(
        params, mesh_data, tet_mesh, ingest_report, _stage)

    _stage("layers")
    layers, relief = _layers_stage(params, tet_mesh, mesh_data, scalar_field, region_dependency_graph)

    _stage("toolpath2d")
    layers, skin_result = _toolpath2d_stage(params, tet_mesh, scalar_field, layers, mesh_data, overhang_map, relief)

    _stage("scheduling")
    print("[main] Etape 7/10 - couleur + ordonnancement")
    colored_layers, schedule = scheduling_run(
        layers, mesh_data, tet_mesh, params.color_map, region_dependency_graph, scalar_field, params.scheduling
    )
    print(f"[main]   {len(schedule.passes)} passe(s) d'impression")

    _stage("machine_toolpath")
    toolpath, step8_diagnostics = _machine_toolpath_stage(params, tet_mesh, scalar_field, colored_layers, schedule,
                                                          skin_result)
    toolpath, travel_routing_diagnostics, support_check_report = _post_toolpath_stages(params, toolpath, ingest_report)

    _stage("collision")
    toolpath, collision_report = _collision_stage(params, toolpath)

    _stage("adjustment")
    adjusted_toolpath, adjustment_report = _adjustment_stage(params, toolpath, collision_report, step8_diagnostics)

    _stage(None)
    return PipelineResult(
        mesh_data=mesh_data,
        tet_mesh=tet_mesh,
        overhang_map=overhang_map,
        region_dependency_graph=region_dependency_graph,
        scalar_field=scalar_field,
        layers=layers,
        colored_layers=colored_layers,
        schedule=schedule,
        toolpath=toolpath,
        step8_diagnostics=step8_diagnostics,
        travel_routing_diagnostics=travel_routing_diagnostics,
        support_check_report=support_check_report,
        collision_report=collision_report,
        adjusted_toolpath=adjusted_toolpath,
        adjustment_report=adjustment_report,
        ingest_report=ingest_report,
        relief=relief,
    )


def main(argv: Optional[list[str]] = None) -> int:
    argv = sys.argv[1:] if argv is None else list(argv)
    if argv and argv[0] == "machines":
        from config.machine_profiles import machines_main
        return machines_main(argv[1:])
    if argv and argv[0] in ("slice", "steps"):
        # Protocole d'appel du tranchage (apex/integration/RULES.md, §5 ; contrats C2 et C3).
        import slice_cli
        return slice_cli.slice_main(argv[1:]) if argv[0] == "slice" else slice_cli.steps_main(argv[1:])
    parser = argparse.ArgumentParser(
        description="Orchestrateur du pipeline de slicing 4 axes (step1 -> step10)."
    )
    parser.add_argument("mesh_path", help="Fichier STL/3MF source.")
    parser.add_argument(
        "--resolution", type=float, default=1.5, help="Taille cible de tetraedre (mm). Defaut : 1.5."
    )
    parser.add_argument(
        "--layer-height", type=float, default=0.2, help="Hauteur de couche cible (mm). Defaut : 0.2."
    )
    parser.add_argument(
        "--output-glb", default=None,
        help="Chemin du fichier .glb de visualisation a produire (mesh + couches + trajectoire).",
    )
    parser.add_argument(
        "--no-color-by-print-order", action="store_true",
        help="Desactive le degrade par ordre d'impression sur le mesh source "
             "(bleu #0000ff = imprime en premier, jaune #fff700 = en dernier) "
             "et revient au gris semi-transparent.",
    )
    parser.add_argument(
        "--show-toolpath", action="store_true",
        help="Reaffiche la trajectoire finale ajustee dans le GLB (desactivee par defaut).",
    )
    parser.add_argument(
        "--output-gcode", default=None,
        help="G-code a produire (trajectoire ajustee, export controle : pointe jamais sous le plateau).",
    )
    parser.add_argument(
        "--mesher", choices=("tetgen", "tetranet"), default="tetgen",
        help="Mailleur volumique de l'etape 1 (defaut : tetgen). tetranet tolere trous et faces retournees.",
    )
    args = parser.parse_args(argv)

    params = PipelineParams(resolution=args.resolution, mesher=args.mesher)
    params.layers = LayerParams(layer_height_base=args.layer_height)

    from element_ardor.step1_ingest import MeshIngestError, SurfaceInconsistentError

    try:
        result = run_pipeline(args.mesh_path, params)
    except MeshIngestError as exc:
        # Modele refuse (RULES du depot apex, §5.2 : code de sortie 3) - message lisible par l'utilisateur.
        import json as _json

        diagnostic = getattr(exc, "diagnostic", None)
        print(_json.dumps({"type": "log", "level": "error", "code": "surface_inconsistent"
                           if isinstance(exc, SurfaceInconsistentError) else "model_refused",
                           "message": str(exc), "diagnostic": diagnostic,
                           "error_code": getattr(exc, "code", None)}, default=str), file=sys.stderr)
        print(str(exc), file=sys.stderr)
        return 3
    if args.output_gcode:
        _lines, report = export_gcode_checked(result.adjusted_toolpath, params, args.output_gcode)
        print(f"[main] G-code ecrit : {args.output_gcode} ({report.moves} mouvements)")

    if args.output_glb:
        from file_io.visualization_export import export_visualization_glb

        export_visualization_glb(
            result,
            args.output_glb,
            color_by_print_order=not args.no_color_by_print_order,
            show_toolpath=args.show_toolpath,
        )
        print(f"[main] Visualisation ecrite : {args.output_glb}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
