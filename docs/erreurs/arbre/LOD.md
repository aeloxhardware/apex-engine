# LOD : ingestion du modèle (étape 1, element_ardor/step1_*.py)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones
- `LOD.A` non attribuée (100 codes, `LOD.A.0.0` à `LOD.A.9.9`)
- `LOD.B` non attribuée (100 codes, `LOD.B.0.0` à `LOD.B.9.9`)
- `LOD.C` non attribuée (100 codes, `LOD.C.0.0` à `LOD.C.9.9`)
- `LOD.D` non attribuée (100 codes, `LOD.D.0.0` à `LOD.D.9.9`)
- `LOD.E` non attribuée (100 codes, `LOD.E.0.0` à `LOD.E.9.9`)

### Zone `LOD.F` : fichier d'entrée
- `LOD.F.0.0` **repli** : fichier d'entrée : emplacement non précisé

#### Emplacement `LOD.F.1` : lecture du fichier
- `LOD.F.1.0` **repli** : lecture du fichier : nature non précisée
- `LOD.F.1.1` **hypothese** : fichier introuvable ou illisible [F, entree]
- `LOD.F.1.2` **verifie** : le fichier ne contient aucune géométrie [F, entree]
- `LOD.F.1.3` **verifie** : le fichier est chargé mais ne contient aucune face [F, entree]
- `LOD.F.1.4` **verifie** : le fichier ne donne pas un maillage exploitable [F, entree]
- `LOD.F.1.5` **verifie** : plusieurs objets alors que allow_multi_mesh est faux [F, entree]
- `LOD.F.1.6` **non_attribue** : (non attribué)
- `LOD.F.1.7` **non_attribue** : (non attribué)
- `LOD.F.1.8` **non_attribue** : (non attribué)
- `LOD.F.1.9` **non_attribue** : (non attribué)

#### Emplacement `LOD.F.2` : échelle et dimensions
- `LOD.F.2.0` **repli** : échelle et dimensions : nature non précisée
- `LOD.F.2.1` **verifie** : modèle trop grand pour le plateau [F, entree]
- `LOD.F.2.2` **hypothese** : unités ou échelle incohérentes [D, entree]
- `LOD.F.2.3` **hypothese** : modèle microscopique (échelle erronée) [D, entree]
- `LOD.F.2.4` **non_attribue** : (non attribué)
- `LOD.F.2.5` **non_attribue** : (non attribué)
- `LOD.F.2.6` **non_attribue** : (non attribué)
- `LOD.F.2.7` **non_attribue** : (non attribué)
- `LOD.F.2.8` **non_attribue** : (non attribué)
- `LOD.F.2.9` **non_attribue** : (non attribué)
- `LOD.F.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `LOD.F.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `LOD.F.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `LOD.F.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `LOD.F.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `LOD.F.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `LOD.F.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `LOD.G` non attribuée (100 codes, `LOD.G.0.0` à `LOD.G.9.9`)
- `LOD.H` non attribuée (100 codes, `LOD.H.0.0` à `LOD.H.9.9`)
- `LOD.I` non attribuée (100 codes, `LOD.I.0.0` à `LOD.I.9.9`)

### Zone `LOD.J` : jonctions (étape 1b)
- `LOD.J.0.0` **repli** : jonctions (étape 1b) : emplacement non précisé

#### Emplacement `LOD.J.1` : détection des jonctions
- `LOD.J.1.0` **repli** : détection des jonctions : nature non précisée
- `LOD.J.1.1` **hypothese** : jonction non détectée [S, geometrie]
- `LOD.J.1.2` **hypothese** : fausse jonction détectée [S, geometrie]
- `LOD.J.1.3` **non_attribue** : (non attribué)
- `LOD.J.1.4` **non_attribue** : (non attribué)
- `LOD.J.1.5` **non_attribue** : (non attribué)
- `LOD.J.1.6` **non_attribue** : (non attribué)
- `LOD.J.1.7` **non_attribue** : (non attribué)
- `LOD.J.1.8` **non_attribue** : (non attribué)
- `LOD.J.1.9` **non_attribue** : (non attribué)
- `LOD.J.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `LOD.J.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `LOD.J.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `LOD.J.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `LOD.J.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `LOD.J.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `LOD.J.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `LOD.J.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `LOD.K` non attribuée (100 codes, `LOD.K.0.0` à `LOD.K.9.9`)
- `LOD.L` non attribuée (100 codes, `LOD.L.0.0` à `LOD.L.9.9`)

### Zone `LOD.M` : ressources
- `LOD.M.0.0` **repli** : ressources : emplacement non précisé

#### Emplacement `LOD.M.1` : mémoire et temps
- `LOD.M.1.0` **repli** : mémoire et temps : nature non précisée
- `LOD.M.1.1` **hypothese** : mémoire insuffisante à l'ingestion [F, ressource]
- `LOD.M.1.2` **hypothese** : ingestion anormalement longue [D, ressource]
- `LOD.M.1.3` **non_attribue** : (non attribué)
- `LOD.M.1.4` **non_attribue** : (non attribué)
- `LOD.M.1.5` **non_attribue** : (non attribué)
- `LOD.M.1.6` **non_attribue** : (non attribué)
- `LOD.M.1.7` **non_attribue** : (non attribué)
- `LOD.M.1.8` **non_attribue** : (non attribué)
- `LOD.M.1.9` **non_attribue** : (non attribué)
- `LOD.M.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `LOD.M.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `LOD.M.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `LOD.M.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `LOD.M.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `LOD.M.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `LOD.M.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `LOD.M.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `LOD.N` non attribuée (100 codes, `LOD.N.0.0` à `LOD.N.9.9`)
- `LOD.O` non attribuée (100 codes, `LOD.O.0.0` à `LOD.O.9.9`)
- `LOD.P` non attribuée (100 codes, `LOD.P.0.0` à `LOD.P.9.9`)
- `LOD.Q` non attribuée (100 codes, `LOD.Q.0.0` à `LOD.Q.9.9`)
- `LOD.R` non attribuée (100 codes, `LOD.R.0.0` à `LOD.R.9.9`)

### Zone `LOD.S` : surface (triangles)
- `LOD.S.0.0` **repli** : surface (triangles) : emplacement non précisé

#### Emplacement `LOD.S.1` : topologie
- `LOD.S.1.0` **repli** : topologie : nature non précisée
- `LOD.S.1.1` **verifie** : surface non étanche après réparation [F, geometrie]
- `LOD.S.1.2` **hypothese** : arêtes non manifold [F, geometrie]
- `LOD.S.1.3` **verifie** : surface irréparable [F, geometrie]
- `LOD.S.1.4` **verifie** : surface incohérente après maillage volumique [F, geometrie]
- `LOD.S.1.5` **non_attribue** : (non attribué)
- `LOD.S.1.6` **non_attribue** : (non attribué)
- `LOD.S.1.7` **non_attribue** : (non attribué)
- `LOD.S.1.8` **non_attribue** : (non attribué)
- `LOD.S.1.9` **non_attribue** : (non attribué)

#### Emplacement `LOD.S.2` : dégénérescences
- `LOD.S.2.0` **repli** : dégénérescences : nature non précisée
- `LOD.S.2.1` **hypothese** : triangles d'aire nulle [D, geometrie]
- `LOD.S.2.2` **hypothese** : sommets dupliqués non soudés [D, geometrie]
- `LOD.S.2.3` **verifie** : parois plus fines que la maille [S, geometrie]
- `LOD.S.2.4` **non_attribue** : (non attribué)
- `LOD.S.2.5` **non_attribue** : (non attribué)
- `LOD.S.2.6` **non_attribue** : (non attribué)
- `LOD.S.2.7` **non_attribue** : (non attribué)
- `LOD.S.2.8` **non_attribue** : (non attribué)
- `LOD.S.2.9` **non_attribue** : (non attribué)

#### Emplacement `LOD.S.3` : auto-intersections de la surface
- `LOD.S.3.0` **repli** : auto-intersections de la surface : nature non précisée
- `LOD.S.3.1` **hypothese** : auto-intersections détectées [D, geometrie]
- `LOD.S.3.2` **verifie** : auto-intersections que TetGen refuse et que la réparation ne corrige pas [F, geometrie]
- `LOD.S.3.3` **hypothese** : résolution des auto-intersections trop longue [D, ressource]
- `LOD.S.3.4` **non_attribue** : (non attribué)
- `LOD.S.3.5` **non_attribue** : (non attribué)
- `LOD.S.3.6` **non_attribue** : (non attribué)
- `LOD.S.3.7` **non_attribue** : (non attribué)
- `LOD.S.3.8` **non_attribue** : (non attribué)
- `LOD.S.3.9` **non_attribue** : (non attribué)
- `LOD.S.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `LOD.S.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `LOD.S.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `LOD.S.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `LOD.S.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `LOD.S.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `LOD.T` non attribuée (100 codes, `LOD.T.0.0` à `LOD.T.9.9`)
- `LOD.U` non attribuée (100 codes, `LOD.U.0.0` à `LOD.U.9.9`)
- `LOD.V` non attribuée (100 codes, `LOD.V.0.0` à `LOD.V.9.9`)
- `LOD.W` non attribuée (100 codes, `LOD.W.0.0` à `LOD.W.9.9`)
- `LOD.X` non attribuée (100 codes, `LOD.X.0.0` à `LOD.X.9.9`)
- `LOD.Y` non attribuée (100 codes, `LOD.Y.0.0` à `LOD.Y.9.9`)

### Zone `LOD.Z` : non classé
- `LOD.Z.0.0` **repli** : erreur non classée dans : ingestion du modèle (étape 1, element_ardor/step1_*.py)
- `LOD.Z.0.1` à `LOD.Z.9.9` réservés (aucun détail dans la zone Z)
