# TET : maillage volumique en tétraèdres (step1_tetgen_*.py, _tetrahedralize_worker.py)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones
- `TET.A` non attribuée (100 codes, `TET.A.0.0` à `TET.A.9.9`)
- `TET.B` non attribuée (100 codes, `TET.B.0.0` à `TET.B.9.9`)
- `TET.C` non attribuée (100 codes, `TET.C.0.0` à `TET.C.9.9`)
- `TET.D` non attribuée (100 codes, `TET.D.0.0` à `TET.D.9.9`)
- `TET.E` non attribuée (100 codes, `TET.E.0.0` à `TET.E.9.9`)
- `TET.F` non attribuée (100 codes, `TET.F.0.0` à `TET.F.9.9`)

### Zone `TET.G` : TetGen
- `TET.G.0.0` **repli** : TetGen : emplacement non précisé

#### Emplacement `TET.G.1` : exécution
- `TET.G.1.0` **repli** : exécution : nature non précisée
- `TET.G.1.1` **verifie** : plantage de TetGen [F, natif]
- `TET.G.1.2` **verifie** : conflit de noms de fichiers temporaires [F, natif]
- `TET.G.1.3` **hypothese** : TetGen dépasse le délai [F, ressource]
- `TET.G.1.4` **hypothese** : TetGen échoue avec un code de retour [F, natif]
- `TET.G.1.5` **non_attribue** : (non attribué)
- `TET.G.1.6` **non_attribue** : (non attribué)
- `TET.G.1.7` **non_attribue** : (non attribué)
- `TET.G.1.8` **non_attribue** : (non attribué)
- `TET.G.1.9` **non_attribue** : (non attribué)

#### Emplacement `TET.G.2` : graines et trous
- `TET.G.2.0` **repli** : graines et trous : nature non précisée
- `TET.G.2.1` **verifie** : aucun point intérieur garanti trouvé par échantillonnage [F, geometrie]
- `TET.G.2.2` **verifie** : graine de raffinement tombée dans une zone de jonction [F, geometrie]
- `TET.G.2.3` **verifie** : coque vide ou dégénérée, point intérieur impossible [F, geometrie]
- `TET.G.2.4` **verifie** : aucune graine « rest » hors de toutes les zones de jonction [F, geometrie]
- `TET.G.2.5` **verifie** : graine « rest » impossible à pousser à l'intérieur sans retomber en zone de jonction [F, geometrie]
- `TET.G.2.6` **non_attribue** : (non attribué)
- `TET.G.2.7` **non_attribue** : (non attribué)
- `TET.G.2.8` **non_attribue** : (non attribué)
- `TET.G.2.9` **non_attribue** : (non attribué)

#### Emplacement `TET.G.3` : processus de travail
- `TET.G.3.0` **repli** : processus de travail : nature non précisée
- `TET.G.3.1` **hypothese** : worker TetGen sans réponse [F, ressource]
- `TET.G.3.2` **hypothese** : worker TetGen tué par le système [F, ressource]
- `TET.G.3.3` **non_attribue** : (non attribué)
- `TET.G.3.4` **non_attribue** : (non attribué)
- `TET.G.3.5` **non_attribue** : (non attribué)
- `TET.G.3.6` **non_attribue** : (non attribué)
- `TET.G.3.7` **non_attribue** : (non attribué)
- `TET.G.3.8` **non_attribue** : (non attribué)
- `TET.G.3.9` **non_attribue** : (non attribué)
- `TET.G.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `TET.G.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `TET.G.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `TET.G.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `TET.G.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `TET.G.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `TET.H` non attribuée (100 codes, `TET.H.0.0` à `TET.H.9.9`)
- `TET.I` non attribuée (100 codes, `TET.I.0.0` à `TET.I.9.9`)
- `TET.J` non attribuée (100 codes, `TET.J.0.0` à `TET.J.9.9`)
- `TET.K` non attribuée (100 codes, `TET.K.0.0` à `TET.K.9.9`)
- `TET.L` non attribuée (100 codes, `TET.L.0.0` à `TET.L.9.9`)

### Zone `TET.M` : ressources
- `TET.M.0.0` **repli** : ressources : emplacement non précisé

#### Emplacement `TET.M.1` : taille
- `TET.M.1.0` **repli** : taille : nature non précisée
- `TET.M.1.1` **hypothese** : nombre de tétraèdres excessif [F, ressource]
- `TET.M.1.2` **hypothese** : tétraédralisation anormalement longue [D, ressource]
- `TET.M.1.3` **non_attribue** : (non attribué)
- `TET.M.1.4` **non_attribue** : (non attribué)
- `TET.M.1.5` **non_attribue** : (non attribué)
- `TET.M.1.6` **non_attribue** : (non attribué)
- `TET.M.1.7` **non_attribue** : (non attribué)
- `TET.M.1.8` **non_attribue** : (non attribué)
- `TET.M.1.9` **non_attribue** : (non attribué)
- `TET.M.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `TET.M.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `TET.M.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `TET.M.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `TET.M.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `TET.M.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `TET.M.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `TET.M.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `TET.N` non attribuée (100 codes, `TET.N.0.0` à `TET.N.9.9`)
- `TET.O` non attribuée (100 codes, `TET.O.0.0` à `TET.O.9.9`)
- `TET.P` non attribuée (100 codes, `TET.P.0.0` à `TET.P.9.9`)

### Zone `TET.Q` : qualité du maillage
- `TET.Q.0.0` **repli** : qualité du maillage : emplacement non précisé

#### Emplacement `TET.Q.1` : éléments
- `TET.Q.1.0` **repli** : éléments : nature non précisée
- `TET.Q.1.1` **verifie** : volume nul : sommets distincts, coplanaires ou alignés (compté, avertissement) [D, geometrie]
- `TET.Q.1.2` **hypothese** : tétraèdre inversé [S, geometrie]
- `TET.Q.1.3` **verifie** : tétraèdre dont le centre est à l'intérieur d'un autre : le maillage se recouvre, champ multivalué [F, geometrie]
- `TET.Q.1.4` **hypothese** : éléments très aplatis [D, geometrie]
- `TET.Q.1.5` **verifie** : volume non fini, ou coordonnée aberrante (plus de 1 km) [F, numerique]
- `TET.Q.1.6` **verifie** : deux sommets distincts de mêmes coordonnées (compté, avertissement) [D, geometrie]
- `TET.Q.1.7` **non_attribue** : (non attribué)
- `TET.Q.1.8` **non_attribue** : (non attribué)
- `TET.Q.1.9` **non_attribue** : (non attribué)

#### Emplacement `TET.Q.2` : couverture
- `TET.Q.2.0` **repli** : couverture : nature non précisée
- `TET.Q.2.1` **hypothese** : volume non couvert par les tétraèdres [S, geometrie]
- `TET.Q.2.2` **non_attribue** : (non attribué)
- `TET.Q.2.3` **non_attribue** : (non attribué)
- `TET.Q.2.4` **non_attribue** : (non attribué)
- `TET.Q.2.5` **non_attribue** : (non attribué)
- `TET.Q.2.6` **non_attribue** : (non attribué)
- `TET.Q.2.7` **non_attribue** : (non attribué)
- `TET.Q.2.8` **non_attribue** : (non attribué)
- `TET.Q.2.9` **non_attribue** : (non attribué)

#### Emplacement `TET.Q.3` : indices de sommets
- `TET.Q.3.0` **repli** : indices de sommets : nature non précisée
- `TET.Q.3.1` **verifie** : indice de sommet hors bornes [F, interne]
- `TET.Q.3.2` **verifie** : même indice de sommet répété dans un tétraèdre (compté, avertissement) [D, interne]
- `TET.Q.3.3` **non_attribue** : (non attribué)
- `TET.Q.3.4` **non_attribue** : (non attribué)
- `TET.Q.3.5` **non_attribue** : (non attribué)
- `TET.Q.3.6` **non_attribue** : (non attribué)
- `TET.Q.3.7` **non_attribue** : (non attribué)
- `TET.Q.3.8` **non_attribue** : (non attribué)
- `TET.Q.3.9` **non_attribue** : (non attribué)

#### Emplacement `TET.Q.4` : repli du maillage (auto-intersection)
- `TET.Q.4.0` **repli** : repli du maillage (auto-intersection) : nature non précisée
- `TET.Q.4.1` **verifie** : deux tétraèdres voisins du même côté de leur face commune : le maillage se replie [F, geometrie]
- `TET.Q.4.2` **verifie** : face partagée par plus de deux tétraèdres : le maillage se recouvre [F, geometrie]
- `TET.Q.4.3` **non_attribue** : (non attribué)
- `TET.Q.4.4` **non_attribue** : (non attribué)
- `TET.Q.4.5` **non_attribue** : (non attribué)
- `TET.Q.4.6` **non_attribue** : (non attribué)
- `TET.Q.4.7` **non_attribue** : (non attribué)
- `TET.Q.4.8` **non_attribue** : (non attribué)
- `TET.Q.4.9` **non_attribue** : (non attribué)
- `TET.Q.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `TET.Q.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `TET.Q.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `TET.Q.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `TET.Q.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `TET.R` non attribuée (100 codes, `TET.R.0.0` à `TET.R.9.9`)

### Zone `TET.S` : sommets
- `TET.S.0.0` **repli** : sommets : emplacement non précisé

#### Emplacement `TET.S.1` : soudage
- `TET.S.1.0` **repli** : soudage : nature non précisée
- `TET.S.1.1` **hypothese** : sommets coïncidents non soudés [S, geometrie]
- `TET.S.1.2` **hypothese** : sommets isolés [D, geometrie]
- `TET.S.1.3` **non_attribue** : (non attribué)
- `TET.S.1.4` **non_attribue** : (non attribué)
- `TET.S.1.5` **non_attribue** : (non attribué)
- `TET.S.1.6` **non_attribue** : (non attribué)
- `TET.S.1.7` **non_attribue** : (non attribué)
- `TET.S.1.8` **non_attribue** : (non attribué)
- `TET.S.1.9` **non_attribue** : (non attribué)

#### Emplacement `TET.S.2` : valeurs des coordonnées
- `TET.S.2.0` **repli** : valeurs des coordonnées : nature non précisée
- `TET.S.2.1` **verifie** : coordonnée de sommet non finie (NaN ou infinie) [F, numerique]
- `TET.S.2.2` **non_attribue** : (non attribué)
- `TET.S.2.3` **non_attribue** : (non attribué)
- `TET.S.2.4` **non_attribue** : (non attribué)
- `TET.S.2.5` **non_attribue** : (non attribué)
- `TET.S.2.6` **non_attribue** : (non attribué)
- `TET.S.2.7` **non_attribue** : (non attribué)
- `TET.S.2.8` **non_attribue** : (non attribué)
- `TET.S.2.9` **non_attribue** : (non attribué)
- `TET.S.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `TET.S.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `TET.S.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `TET.S.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `TET.S.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `TET.S.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `TET.S.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `TET.T` non attribuée (100 codes, `TET.T.0.0` à `TET.T.9.9`)
- `TET.U` non attribuée (100 codes, `TET.U.0.0` à `TET.U.9.9`)
- `TET.V` non attribuée (100 codes, `TET.V.0.0` à `TET.V.9.9`)
- `TET.W` non attribuée (100 codes, `TET.W.0.0` à `TET.W.9.9`)
- `TET.X` non attribuée (100 codes, `TET.X.0.0` à `TET.X.9.9`)
- `TET.Y` non attribuée (100 codes, `TET.Y.0.0` à `TET.Y.9.9`)

### Zone `TET.Z` : non classé
- `TET.Z.0.0` **repli** : erreur non classée dans : maillage volumique en tétraèdres (step1_tetgen_*.py, _tetrahedralize_worker.py)
- `TET.Z.0.1` à `TET.Z.9.9` réservés (aucun détail dans la zone Z)
