# Arborescence des codes d'erreur Apex

Fichier généré par `scripts/gen_error_codes.py` depuis `registre.txt`. Ne pas modifier.

Format `PPP.Z.L.N` : 3 lettres (étape), 1 lettre (zone), 1 chiffre (emplacement), 1 chiffre (nature).
Chaque niveau n'a de sens que dans son parent. `0` = non précisé ; la zone `Z` = non classé.

| Préfixe | Libellé | vérifiés | hypothèses | repli | réservés | non attribués |
|---|---|---|---|---|---|---|
| [`AEO`](arbre/AEO.md) | Element Aeolis, tranchage alternatif (element_aeolis/) | 6 | 0 | 5 | 117 | 2472 |
| [`EXP`](arbre/EXP.md) | export du G-code et en-tête chiffré (file_io/) | 1 | 7 | 9 | 135 | 2448 |
| [`FEL`](arbre/FEL.md) | champ scalaire par la méthode de la chaleur (étape 4, step4_field_solver.py) | 5 | 15 | 14 | 135 | 2431 |
| [`FIL`](arbre/FIL.md) | remplissage, ponts, couches pleines (step6_infill.py, step6_bridge_runs.py, step6_solid.py) | 0 | 5 | 7 | 126 | 2462 |
| [`FIX`](arbre/FIX.md) | réparation du maillage (mesh_doctor.py, step1_repair.py) | 2 | 3 | 5 | 117 | 2473 |
| [`GUI`](arbre/GUI.md) | interface TypeScript (dépôt séparé, non relu ici : tout est hypothèse) | 0 | 4 | 7 | 126 | 2463 |
| [`HIT`](arbre/HIT.md) | simulation de collision (étape 9, step9_*.py) | 0 | 6 | 6 | 117 | 2471 |
| [`JUT`](arbre/JUT.md) | surplombs (étape 2, step2_overhang.py) | 0 | 7 | 8 | 126 | 2459 |
| [`LAY`](arbre/LAY.md) | couches : isosurfaces, ordre, contours (étape 5, 5b, 5c, 5d) | 3 | 9 | 11 | 135 | 2442 |
| [`LOD`](arbre/LOD.md) | ingestion du modèle (étape 1, element_ardor/step1_*.py) | 10 | 12 | 12 | 135 | 2431 |
| [`MAC`](arbre/MAC.md) | trajectoires machine (étape 8, 8b, step8_*.py) | 1 | 7 | 9 | 135 | 2448 |
| [`NAT`](arbre/NAT.md) | noyau natif C++ (core/_cpp.py, cpp/) | 1 | 5 | 7 | 126 | 2461 |
| [`NET`](arbre/NET.md) | TetraNet, maillage natif (tetranet/) | 4 | 2 | 10 | 135 | 2449 |
| [`PAK`](arbre/PAK.md) | contrat moteur et interface (CONTRACT_CHANGES.md, config/schema.py) | 0 | 7 | 7 | 126 | 2460 |
| [`PAT`](arbre/PAT.md) | trajectoires 2D, contours (étape 6, step6_toolpath2d.py) | 1 | 3 | 5 | 117 | 2474 |
| [`QUE`](arbre/QUE.md) | couleurs et planification de l'ordre d'impression (étape 7, step7_*.py) | 1 | 4 | 5 | 117 | 2473 |
| [`RIG`](arbre/RIG.md) | profils de machine, de tête et de plateau (res/machines/, config/machine_profiles.py) | 1 | 6 | 7 | 126 | 2460 |
| [`RUN`](arbre/RUN.md) | orchestration, options d'exécution, progression (main.py, core/runtime.py, core/progress.py) | 0 | 11 | 11 | 144 | 2434 |
| [`SEG`](arbre/SEG.md) | segmentation en régions (étape 3, step3_segmentation.py) | 1 | 5 | 6 | 117 | 2471 |
| [`SUP`](arbre/SUP.md) | vérification d'appui sur la trajectoire réelle (étape 9b, step9b_support_check.py) | 0 | 3 | 3 | 108 | 2486 |
| [`TET`](arbre/TET.md) | maillage volumique en tétraèdres (step1_tetgen_*.py, _tetrahedralize_worker.py) | 16 | 11 | 15 | 135 | 2423 |
| [`TUN`](arbre/TUN.md) | ajustement et réorientation (étape 10, step10_*.py) | 0 | 4 | 5 | 117 | 2474 |

Total : 57200 combinaisons ; hypothese 136, non_attribue 54065, repli 174, reserve 2772, verifie 53.
La liste complète, une ligne par combinaison, est dans `tous_les_codes.csv`.
