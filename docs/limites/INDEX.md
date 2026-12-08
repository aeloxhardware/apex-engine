# Registre des limites numérotées

Une limite = un fichier `NNN.md` (texte intégral, historique compris). Ce registre remplace la section
« Limites de conception importantes » de l'ancien `CLAUDE.md` (R-030 point 7, limite dure n° 10).
Les numéros sont ceux cités partout dans le code (`limite #NN`). Mesures chiffrées : archives datées,
à relire avec la voie unique « chaleur » (CLAUDE.md).

| N° | Titre |
|---|---|
| [1](001.md) | Le plateau d'impression n'est connu qu'à partir de l'étape 3 |
| [2](002.md) | `is_bridge` et `is_overhang` ne sont PAS mutuellement exclusifs |
| [3](003.md) | `bridge_max_gap_distance` doit être calibré relativement à l'échelle du modèle |
| [4](004.md) | La compatibilité face/direction (step3) se teste comme un surplomb, pas un |
| [5](005.md) | Le graphe de dépendances entre régions doit se baser sur une référence globale |
| [6](006.md) | Directions candidates 4 axes vs 5 axes |
| [8](008.md) | `TetMesh.tet_adjacency` (adjacence nœud-nœud) ne doit PAS servir de poids au |
| [9](009.md) | Un système Laplacien pur est singulier |
| [10](010.md) | Marching tetrahedra (étape 5) doit orienter ses triangles à partir des valeurs de |
| [11](011.md) | Le sens de parcours (winding) d'un contour extérieur et d'un trou intérieur |
| [12](012.md) | L'espacement des isovaleurs (étape 5) ne peut être qu'approximativement |
| [13](013.md) | Une paroi plus fine que `nozzle_width * wall_count` ne peut pas recevoir |
| [16](016.md) | Un trou temporaire n'est scellé que par la matière déposée APRÈS lui |
| [17](017.md) | Une `ColorMap` par face ne peut pas représenter une frontière plus fine |
| [18](018.md) | Le système doit décrire une cinématique de rotation ARBITRAIRE (N axes |
| [19](019.md) | Singularité géométrique au centre du plateau (`R=0`) : `C` est |
| [23](023.md) | Une ré-segmentation ne peut PAS être locale, contrairement à ce que |
| [24](024.md) | Une réorientation ponctuelle peut casser le lissage temporel que |
| [25](025.md) | Corollaire de la limite #21 pour la conception des FIXTURES de test |
| [27](027.md) | La boucle de distance point-capsule de `_check_printed_part` était en |
| [35](035.md) | Le mécanisme `bgmesh`/`metric` de TetGen (maillage de fond portant un |
| [41](041.md) | Repère visuel demandé pour le GLB de visualisation |
| [49](049.md) | Fix de la limite #46 (trajets à vide sans routage) — palliatif |
| [56](056.md) | PORTAGE C++ — pas 0 (socle de build) et pas 1 (index spatial) FAITS |
| [58](058.md) | Étape 8 : la tête était RETOURNÉE sur toutes les couches (corrigé le |
| [59](059.md) | Cinématique : sur la machine ACTUELLE, C est IMPOSÉ par la position du |
| [61](061.md) | Export G-code (`file_io/gcode_export.py`, écrit le 2026-09-30) |
| [62](062.md) | step9 : contrôle rapide par arbre k-d (`CollisionSimParams.fast_kdtree` |
| [63](063.md) | Étape 8 : filtre médian des axes d'orientation libres |
| [64](064.md) | Nouvelle référence step9b, mécanismes opt-in tranchés, et les |
| [65](065.md) | Étape 6 : des trous dans TOUTES les parois, depuis l'activation du |
| [66](066.md) | Étape 10 : en mode exact, aucune réorientation ne pouvait réussir |
| [67](067.md) | Étape 5b : ORDRE DES COUCHES CONTRAINT PAR LA TÊTE |
| [69](069.md) | Normale par point ACTIVÉE par défaut (2026-10-06, décision de |
| [71](071.md) | Suite autonome du 2026-10-06 (hors UI) : sept points traités |
| [72](072.md) | Points 6 a 9 du DT (2026-10-06, `config.g` confirme actif par l'utilisateur) |
| [73](073.md) | Pipeline complet de death : 124 s -> 37 s (2026-10-06), resultats identiques |
| [74](074.md) | Session autonome du 2026-10-07 (sans essai machine) : supports de l'étape 10 |
| [76](076.md) | Pose du modèle sur le plateau à l'ingestion (`place_on_platform`, 2026-10-13 |
| [79](079.md) | Champ = DISTANCE AU PLATEAU par la méthode de la chaleur (`use_heat_geodesic_field`) |
| [80](080.md) | Étape 6 : un anneau était coupé à CHAQUE oscillation numérique du champ |
| [81](081.md) | `InfillPattern.OSCILLATING_SPIRAL` (2026-10-24, opt-in, jamais activé par |
| [82](082.md) | Portage natif, session autonome du 2026-10-26 (poste Linux, g++ 13, Python 3.13) |
| [83](083.md) | Protocole d'appel du tranchage (R-003, contrats C2 et C3) et numéro de contrat (R-002) |
| [84](084.md) | Second algorithme « Element Aeolis » (nom choisi par l'utilisateur le 2026-10-29) : tranchage non planaire « surface en hauteur » (dossier ` |
| [84b](084b.md) | Element Aeolis tranche toute géométrie (2026-10-31, demande de l'utilisateur : « Aeolis doit supporter tous les |
| [85](085.md) | Famille de noms des algorithmes de tranchage (décision de l'utilisateur, 2026-10-29) : toujours préfixés |
| [86](086.md) | Limite connue : fidélité de la coque avec TetraNet, parois plus fines que la maille |
| [87](087.md) | Relief LOCAL du moteur général d'Element Aeolis : chaque surface tournée vers le haut est épousée par une peau, parois planes (Benchy, 2026-11-14/15) |
| [88](088.md) | Element Ardor imprime comme un trancheur classique hors des vrais surplombs : couches planes, couches pleines, projection dans le plan de la couche (Benchy, 2026-11-18/19) |
| [89](089.md) | Lissage non planaire d'Ardor rouvert sur les couches planes (P2 rapide, re-calage des bandes, substitut de P4), contours exacts des couches planes (étape 5d) (Benchy, 2026-11-19) |
| [90](090.md) | Lissage d'Ardor : le creusement garde le contour projeté loin de la peau, bouts de remplissage de moins de 0,8 mm retirés (Benchy, 2026-11-24) |
| [91](091.md) | Étape 5d : section du STL acceptée jusqu'à 1 mm quand elle est sans rivale (dessus de la cheminée du Benchy en labyrinthe, 2026-11-25) |
| [92](092.md) | Couches conformes sous les grandes surfaces en pente, contours des couches courbes pris sur le STL (étape 5e), découpage en tronçons réservé aux anneaux de plus de 20° (Benchy, 2026-11-25) |
| [93](093.md) | Plateau infini : la tête ne passe jamais sous le plan du plateau (borne de hauteur active, plateau en demi-espace à l'étape 9) ; points « support de secours » non comptés (2026-11-25) |
| [94](094.md) | Benchy : remplissage à 45°, couture du toit (lignes pleines redécoupées), éclat de maillage détaché du porte-canne, complétion de l'étape 5e (2026-11-25) |
| [95](095.md) | Dessus des couches conformes et dessus plats en dentelle selon la finesse du maillage : grille des isovaleurs calée sur les surfaces parallèles aux couches (Benchy à la finesse 0,8 de l'interface, 2026-11-26) |
| [96](096.md) | Calage des couches universel : champ exact sous les surfaces rendues parallèles et propres, étendue jugée contre l'épaisseur de couche, plafonds plats calés (Benchy basse résolution, 2026-11-27) |
| [97](097.md) | Machine XYZAB (tête A puis B, plateau en Y) : profil, G-code du pivot écrit en parallèle, enveloppe de tête, borne de hauteur à deux axes, appui le long de l'axe de la buse, éventail sous les ponts (2026-11-28) |
| [98](098.md) | Machine XYZAB : deux jeux d'angles pour une même direction de buse, demi-tours de tête dans le G-code (pivot jusqu'à 40 mm sous le plateau), un seul jeu continu (2026-11-29, contrat 15) |
| [99](099.md) | Lissage non planaire sur la XYZAB : tête des passes verticale jusqu'à 60° (comme Aeolis), toit lissé quand l'éventail le rend non parallèle, partition 151 → 95 s, actif par défaut dans l'interface (2026-12-02, contrat 16) |
| [100](100.md) | Lissage non planaire irrégulier : lignes droites sur les zones planes, cordons de bande le long des vrais bords, un seul toit (bande la plus tardive, îlots rattachés), retrait des cordons du corps (2026-12-02, contrat 17) |
| [101](101.md) | Étape 6 : parois intérieures et remplissage pas posés sur leur couche (hauteur interpolée depuis les contours) ; passe `Step6Params.on_layer` avec recoupe et coupure des marches (2026-12-03, opt-in : 9b death −33 %, Benchy −8 à −17 %, mais real_overhang +22 % et collisions en hausse) |
| [102](102.md) | Étape 9b : la ligne voisine de la même couche comptait comme appui ; appui cherché dans les seules couches précédentes, nouvelle référence de 9b (death 1 118 → 2 526 mm), chiffres antérieurs non comparables (2026-12-07) |
| [103](103.md) | Relief façon Element Aeolis dans Ardor : couches de la chaleur déplacées d'un relief δ, peau parallèle aux dessus, couches écrasées non imprimées, débit selon l'épaisseur ; remplace le lissage (Benchy 391 → ~88 s, sans appui −19 %), opt-in : actif au contrat 18, retiré au contrat 19 (anneaux sur le toit, parois en zigzag) (2026-12-08) |
