# RIG : profils de machine, de tête et de plateau (res/machines/, config/machine_profiles.py)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones
- `RIG.A` non attribuée (100 codes, `RIG.A.0.0` à `RIG.A.9.9`)
- `RIG.B` non attribuée (100 codes, `RIG.B.0.0` à `RIG.B.9.9`)
- `RIG.C` non attribuée (100 codes, `RIG.C.0.0` à `RIG.C.9.9`)
- `RIG.D` non attribuée (100 codes, `RIG.D.0.0` à `RIG.D.9.9`)
- `RIG.E` non attribuée (100 codes, `RIG.E.0.0` à `RIG.E.9.9`)
- `RIG.F` non attribuée (100 codes, `RIG.F.0.0` à `RIG.F.9.9`)
- `RIG.G` non attribuée (100 codes, `RIG.G.0.0` à `RIG.G.9.9`)
- `RIG.H` non attribuée (100 codes, `RIG.H.0.0` à `RIG.H.9.9`)
- `RIG.I` non attribuée (100 codes, `RIG.I.0.0` à `RIG.I.9.9`)
- `RIG.J` non attribuée (100 codes, `RIG.J.0.0` à `RIG.J.9.9`)
- `RIG.K` non attribuée (100 codes, `RIG.K.0.0` à `RIG.K.9.9`)
- `RIG.L` non attribuée (100 codes, `RIG.L.0.0` à `RIG.L.9.9`)

### Zone `RIG.M` : profil de machine
- `RIG.M.0.0` **repli** : profil de machine : emplacement non précisé

#### Emplacement `RIG.M.1` : chargement
- `RIG.M.1.0` **repli** : chargement : nature non précisée
- `RIG.M.1.1` **hypothese** : profil de machine introuvable [F, rig]
- `RIG.M.1.2` **hypothese** : profil de machine invalide [F, rig]
- `RIG.M.1.3` **hypothese** : limites d'axe incohérentes [F, rig]
- `RIG.M.1.4` **non_attribue** : (non attribué)
- `RIG.M.1.5` **non_attribue** : (non attribué)
- `RIG.M.1.6` **non_attribue** : (non attribué)
- `RIG.M.1.7` **non_attribue** : (non attribué)
- `RIG.M.1.8` **non_attribue** : (non attribué)
- `RIG.M.1.9` **non_attribue** : (non attribué)
- `RIG.M.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `RIG.M.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `RIG.M.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `RIG.M.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `RIG.M.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `RIG.M.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `RIG.M.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `RIG.M.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `RIG.N` non attribuée (100 codes, `RIG.N.0.0` à `RIG.N.9.9`)
- `RIG.O` non attribuée (100 codes, `RIG.O.0.0` à `RIG.O.9.9`)

### Zone `RIG.P` : plateau
- `RIG.P.0.0` **repli** : plateau : emplacement non précisé

#### Emplacement `RIG.P.1` : dimensions
- `RIG.P.1.0` **repli** : dimensions : nature non précisée
- `RIG.P.1.1` **hypothese** : rayon ou hauteur de plateau absent [F, rig]
- `RIG.P.1.2` **non_attribue** : (non attribué)
- `RIG.P.1.3` **non_attribue** : (non attribué)
- `RIG.P.1.4` **non_attribue** : (non attribué)
- `RIG.P.1.5` **non_attribue** : (non attribué)
- `RIG.P.1.6` **non_attribue** : (non attribué)
- `RIG.P.1.7` **non_attribue** : (non attribué)
- `RIG.P.1.8` **non_attribue** : (non attribué)
- `RIG.P.1.9` **non_attribue** : (non attribué)
- `RIG.P.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `RIG.P.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `RIG.P.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `RIG.P.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `RIG.P.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `RIG.P.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `RIG.P.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `RIG.P.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `RIG.Q` non attribuée (100 codes, `RIG.Q.0.0` à `RIG.Q.9.9`)
- `RIG.R` non attribuée (100 codes, `RIG.R.0.0` à `RIG.R.9.9`)
- `RIG.S` non attribuée (100 codes, `RIG.S.0.0` à `RIG.S.9.9`)

### Zone `RIG.T` : tête d'impression
- `RIG.T.0.0` **repli** : tête d'impression : emplacement non précisé

#### Emplacement `RIG.T.1` : modèle de tête
- `RIG.T.1.0` **repli** : modèle de tête : nature non précisée
- `RIG.T.1.1` **verifie** : modèle de tête inconnu [F, rig]
- `RIG.T.1.2` **hypothese** : géométrie de tête invalide [F, rig]
- `RIG.T.1.3` **hypothese** : longueur de pivot incohérente [F, rig]
- `RIG.T.1.4` **non_attribue** : (non attribué)
- `RIG.T.1.5` **non_attribue** : (non attribué)
- `RIG.T.1.6` **non_attribue** : (non attribué)
- `RIG.T.1.7` **non_attribue** : (non attribué)
- `RIG.T.1.8` **non_attribue** : (non attribué)
- `RIG.T.1.9` **non_attribue** : (non attribué)
- `RIG.T.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `RIG.T.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `RIG.T.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `RIG.T.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `RIG.T.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `RIG.T.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `RIG.T.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `RIG.T.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `RIG.U` non attribuée (100 codes, `RIG.U.0.0` à `RIG.U.9.9`)
- `RIG.V` non attribuée (100 codes, `RIG.V.0.0` à `RIG.V.9.9`)
- `RIG.W` non attribuée (100 codes, `RIG.W.0.0` à `RIG.W.9.9`)
- `RIG.X` non attribuée (100 codes, `RIG.X.0.0` à `RIG.X.9.9`)
- `RIG.Y` non attribuée (100 codes, `RIG.Y.0.0` à `RIG.Y.9.9`)

### Zone `RIG.Z` : non classé
- `RIG.Z.0.0` **repli** : erreur non classée dans : profils de machine, de tête et de plateau (res/machines/, config/machine_profiles.py)
- `RIG.Z.0.1` à `RIG.Z.9.9` réservés (aucun détail dans la zone Z)
