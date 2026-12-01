# LAY : couches : isosurfaces, ordre, contours (étape 5, 5b, 5c, 5d)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones
- `LAY.A` non attribuée (100 codes, `LAY.A.0.0` à `LAY.A.9.9`)
- `LAY.B` non attribuée (100 codes, `LAY.B.0.0` à `LAY.B.9.9`)
- `LAY.C` non attribuée (100 codes, `LAY.C.0.0` à `LAY.C.9.9`)
- `LAY.D` non attribuée (100 codes, `LAY.D.0.0` à `LAY.D.9.9`)
- `LAY.E` non attribuée (100 codes, `LAY.E.0.0` à `LAY.E.9.9`)
- `LAY.F` non attribuée (100 codes, `LAY.F.0.0` à `LAY.F.9.9`)
- `LAY.G` non attribuée (100 codes, `LAY.G.0.0` à `LAY.G.9.9`)
- `LAY.H` non attribuée (100 codes, `LAY.H.0.0` à `LAY.H.9.9`)
- `LAY.I` non attribuée (100 codes, `LAY.I.0.0` à `LAY.I.9.9`)
- `LAY.J` non attribuée (100 codes, `LAY.J.0.0` à `LAY.J.9.9`)

### Zone `LAY.K` : contours et peau (5c)
- `LAY.K.0.0` **repli** : contours et peau (5c) : emplacement non précisé

#### Emplacement `LAY.K.1` : projection des contours
- `LAY.K.1.0` **repli** : projection des contours : nature non précisée
- `LAY.K.1.1` **hypothese** : point projeté hors tolérance [D, geometrie]
- `LAY.K.1.2` **hypothese** : projection échouée [D, geometrie]
- `LAY.K.1.3` **non_attribue** : (non attribué)
- `LAY.K.1.4` **non_attribue** : (non attribué)
- `LAY.K.1.5` **non_attribue** : (non attribué)
- `LAY.K.1.6` **non_attribue** : (non attribué)
- `LAY.K.1.7` **non_attribue** : (non attribué)
- `LAY.K.1.8` **non_attribue** : (non attribué)
- `LAY.K.1.9` **non_attribue** : (non attribué)

#### Emplacement `LAY.K.2` : garde-fou mémoire
- `LAY.K.2.0` **repli** : garde-fou mémoire : nature non précisée
- `LAY.K.2.1` **verifie** : mémoire du processus dépassée, arrêt [F, ressource]
- `LAY.K.2.2` **verifie** : garde-fou mémoire inopérant [D, ressource]
- `LAY.K.2.3` **non_attribue** : (non attribué)
- `LAY.K.2.4` **non_attribue** : (non attribué)
- `LAY.K.2.5` **non_attribue** : (non attribué)
- `LAY.K.2.6` **non_attribue** : (non attribué)
- `LAY.K.2.7` **non_attribue** : (non attribué)
- `LAY.K.2.8` **non_attribue** : (non attribué)
- `LAY.K.2.9` **non_attribue** : (non attribué)
- `LAY.K.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `LAY.K.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `LAY.K.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `LAY.K.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `LAY.K.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `LAY.K.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `LAY.K.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `LAY.L` non attribuée (100 codes, `LAY.L.0.0` à `LAY.L.9.9`)
- `LAY.M` non attribuée (100 codes, `LAY.M.0.0` à `LAY.M.9.9`)
- `LAY.N` non attribuée (100 codes, `LAY.N.0.0` à `LAY.N.9.9`)

### Zone `LAY.O` : ordre des couches
- `LAY.O.0.0` **repli** : ordre des couches : emplacement non précisé

#### Emplacement `LAY.O.1` : tri par isovaleur
- `LAY.O.1.0` **repli** : tri par isovaleur : nature non précisée
- `LAY.O.1.1` **hypothese** : isovaleurs ex æquo, ordre non déterministe [S, interne]
- `LAY.O.1.2` **hypothese** : ordre incompatible avec les dépendances [S, interne]
- `LAY.O.1.3` **non_attribue** : (non attribué)
- `LAY.O.1.4` **non_attribue** : (non attribué)
- `LAY.O.1.5` **non_attribue** : (non attribué)
- `LAY.O.1.6` **non_attribue** : (non attribué)
- `LAY.O.1.7` **non_attribue** : (non attribué)
- `LAY.O.1.8` **non_attribue** : (non attribué)
- `LAY.O.1.9` **non_attribue** : (non attribué)

#### Emplacement `LAY.O.2` : collision d'ordre (5b)
- `LAY.O.2.0` **repli** : collision d'ordre (5b) : nature non précisée
- `LAY.O.2.1` **hypothese** : couche qui heurte une couche déjà imprimée [D, machine]
- `LAY.O.2.2` **non_attribue** : (non attribué)
- `LAY.O.2.3` **non_attribue** : (non attribué)
- `LAY.O.2.4` **non_attribue** : (non attribué)
- `LAY.O.2.5` **non_attribue** : (non attribué)
- `LAY.O.2.6` **non_attribue** : (non attribué)
- `LAY.O.2.7` **non_attribue** : (non attribué)
- `LAY.O.2.8` **non_attribue** : (non attribué)
- `LAY.O.2.9` **non_attribue** : (non attribué)
- `LAY.O.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `LAY.O.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `LAY.O.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `LAY.O.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `LAY.O.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `LAY.O.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `LAY.O.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)

### Zone `LAY.P` : sections planes (5d, étape 4 plane)
- `LAY.P.0.0` **repli** : sections planes (5d, étape 4 plane) : emplacement non précisé

#### Emplacement `LAY.P.1` : section
- `LAY.P.1.0` **repli** : section : nature non précisée
- `LAY.P.1.1` **hypothese** : section vide [D, geometrie]
- `LAY.P.1.2` **hypothese** : section ouverte [S, geometrie]
- `LAY.P.1.3` **non_attribue** : (non attribué)
- `LAY.P.1.4` **non_attribue** : (non attribué)
- `LAY.P.1.5` **non_attribue** : (non attribué)
- `LAY.P.1.6` **non_attribue** : (non attribué)
- `LAY.P.1.7` **non_attribue** : (non attribué)
- `LAY.P.1.8` **non_attribue** : (non attribué)
- `LAY.P.1.9` **non_attribue** : (non attribué)
- `LAY.P.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `LAY.P.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `LAY.P.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `LAY.P.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `LAY.P.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `LAY.P.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `LAY.P.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `LAY.P.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `LAY.Q` non attribuée (100 codes, `LAY.Q.0.0` à `LAY.Q.9.9`)
- `LAY.R` non attribuée (100 codes, `LAY.R.0.0` à `LAY.R.9.9`)
- `LAY.S` non attribuée (100 codes, `LAY.S.0.0` à `LAY.S.9.9`)
- `LAY.T` non attribuée (100 codes, `LAY.T.0.0` à `LAY.T.9.9`)
- `LAY.U` non attribuée (100 codes, `LAY.U.0.0` à `LAY.U.9.9`)
- `LAY.V` non attribuée (100 codes, `LAY.V.0.0` à `LAY.V.9.9`)
- `LAY.W` non attribuée (100 codes, `LAY.W.0.0` à `LAY.W.9.9`)

### Zone `LAY.X` : extraction des isosurfaces (marching tetrahedra)
- `LAY.X.0.0` **repli** : extraction des isosurfaces (marching tetrahedra) : emplacement non précisé

#### Emplacement `LAY.X.1` : extraction
- `LAY.X.1.0` **repli** : extraction : nature non précisée
- `LAY.X.1.1` **verifie** : échec de l'extraction des couches [F, geometrie]
- `LAY.X.1.2` **hypothese** : isosurface non fermée [S, geometrie]
- `LAY.X.1.3` **hypothese** : sommets d'isosurface dupliqués non soudés [S, geometrie]
- `LAY.X.1.4` **non_attribue** : (non attribué)
- `LAY.X.1.5` **non_attribue** : (non attribué)
- `LAY.X.1.6` **non_attribue** : (non attribué)
- `LAY.X.1.7` **non_attribue** : (non attribué)
- `LAY.X.1.8` **non_attribue** : (non attribué)
- `LAY.X.1.9` **non_attribue** : (non attribué)
- `LAY.X.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `LAY.X.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `LAY.X.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `LAY.X.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `LAY.X.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `LAY.X.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `LAY.X.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `LAY.X.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `LAY.Y` non attribuée (100 codes, `LAY.Y.0.0` à `LAY.Y.9.9`)

### Zone `LAY.Z` : non classé
- `LAY.Z.0.0` **repli** : erreur non classée dans : couches : isosurfaces, ordre, contours (étape 5, 5b, 5c, 5d)
- `LAY.Z.0.1` à `LAY.Z.9.9` réservés (aucun détail dans la zone Z)
