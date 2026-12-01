# SEG : segmentation en régions (étape 3, step3_segmentation.py)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones
- `SEG.A` non attribuée (100 codes, `SEG.A.0.0` à `SEG.A.9.9`)
- `SEG.B` non attribuée (100 codes, `SEG.B.0.0` à `SEG.B.9.9`)
- `SEG.C` non attribuée (100 codes, `SEG.C.0.0` à `SEG.C.9.9`)
- `SEG.D` non attribuée (100 codes, `SEG.D.0.0` à `SEG.D.9.9`)
- `SEG.E` non attribuée (100 codes, `SEG.E.0.0` à `SEG.E.9.9`)
- `SEG.F` non attribuée (100 codes, `SEG.F.0.0` à `SEG.F.9.9`)
- `SEG.G` non attribuée (100 codes, `SEG.G.0.0` à `SEG.G.9.9`)
- `SEG.H` non attribuée (100 codes, `SEG.H.0.0` à `SEG.H.9.9`)
- `SEG.I` non attribuée (100 codes, `SEG.I.0.0` à `SEG.I.9.9`)
- `SEG.J` non attribuée (100 codes, `SEG.J.0.0` à `SEG.J.9.9`)
- `SEG.K` non attribuée (100 codes, `SEG.K.0.0` à `SEG.K.9.9`)
- `SEG.L` non attribuée (100 codes, `SEG.L.0.0` à `SEG.L.9.9`)
- `SEG.M` non attribuée (100 codes, `SEG.M.0.0` à `SEG.M.9.9`)
- `SEG.N` non attribuée (100 codes, `SEG.N.0.0` à `SEG.N.9.9`)
- `SEG.O` non attribuée (100 codes, `SEG.O.0.0` à `SEG.O.9.9`)

### Zone `SEG.P` : paramètres
- `SEG.P.0.0` **repli** : paramètres : emplacement non précisé

#### Emplacement `SEG.P.1` : seuils
- `SEG.P.1.0` **repli** : seuils : nature non précisée
- `SEG.P.1.1` **hypothese** : seuils de segmentation incohérents [F, entree]
- `SEG.P.1.2` **non_attribue** : (non attribué)
- `SEG.P.1.3` **non_attribue** : (non attribué)
- `SEG.P.1.4` **non_attribue** : (non attribué)
- `SEG.P.1.5` **non_attribue** : (non attribué)
- `SEG.P.1.6` **non_attribue** : (non attribué)
- `SEG.P.1.7` **non_attribue** : (non attribué)
- `SEG.P.1.8` **non_attribue** : (non attribué)
- `SEG.P.1.9` **non_attribue** : (non attribué)
- `SEG.P.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `SEG.P.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `SEG.P.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `SEG.P.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `SEG.P.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `SEG.P.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `SEG.P.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `SEG.P.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `SEG.Q` non attribuée (100 codes, `SEG.Q.0.0` à `SEG.Q.9.9`)

### Zone `SEG.R` : régions
- `SEG.R.0.0` **repli** : régions : emplacement non précisé

#### Emplacement `SEG.R.1` : découpage
- `SEG.R.1.0` **repli** : découpage : nature non précisée
- `SEG.R.1.1` **verifie** : échec de la segmentation [F, geometrie]
- `SEG.R.1.2` **hypothese** : région vide [D, geometrie]
- `SEG.R.1.3` **hypothese** : région déconnectée de façon inattendue [D, geometrie]
- `SEG.R.1.4` **non_attribue** : (non attribué)
- `SEG.R.1.5` **non_attribue** : (non attribué)
- `SEG.R.1.6` **non_attribue** : (non attribué)
- `SEG.R.1.7` **non_attribue** : (non attribué)
- `SEG.R.1.8` **non_attribue** : (non attribué)
- `SEG.R.1.9` **non_attribue** : (non attribué)

#### Emplacement `SEG.R.2` : graphe de dépendance
- `SEG.R.2.0` **repli** : graphe de dépendance : nature non précisée
- `SEG.R.2.1` **hypothese** : cycle dans le graphe de dépendance [F, interne]
- `SEG.R.2.2` **hypothese** : région orpheline [D, interne]
- `SEG.R.2.3` **non_attribue** : (non attribué)
- `SEG.R.2.4` **non_attribue** : (non attribué)
- `SEG.R.2.5` **non_attribue** : (non attribué)
- `SEG.R.2.6` **non_attribue** : (non attribué)
- `SEG.R.2.7` **non_attribue** : (non attribué)
- `SEG.R.2.8` **non_attribue** : (non attribué)
- `SEG.R.2.9` **non_attribue** : (non attribué)
- `SEG.R.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `SEG.R.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `SEG.R.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `SEG.R.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `SEG.R.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `SEG.R.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `SEG.R.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `SEG.S` non attribuée (100 codes, `SEG.S.0.0` à `SEG.S.9.9`)
- `SEG.T` non attribuée (100 codes, `SEG.T.0.0` à `SEG.T.9.9`)
- `SEG.U` non attribuée (100 codes, `SEG.U.0.0` à `SEG.U.9.9`)
- `SEG.V` non attribuée (100 codes, `SEG.V.0.0` à `SEG.V.9.9`)
- `SEG.W` non attribuée (100 codes, `SEG.W.0.0` à `SEG.W.9.9`)
- `SEG.X` non attribuée (100 codes, `SEG.X.0.0` à `SEG.X.9.9`)
- `SEG.Y` non attribuée (100 codes, `SEG.Y.0.0` à `SEG.Y.9.9`)

### Zone `SEG.Z` : non classé
- `SEG.Z.0.0` **repli** : erreur non classée dans : segmentation en régions (étape 3, step3_segmentation.py)
- `SEG.Z.0.1` à `SEG.Z.9.9` réservés (aucun détail dans la zone Z)
