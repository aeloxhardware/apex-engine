# FIX : réparation du maillage (mesh_doctor.py, step1_repair.py)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones
- `FIX.A` non attribuée (100 codes, `FIX.A.0.0` à `FIX.A.9.9`)
- `FIX.B` non attribuée (100 codes, `FIX.B.0.0` à `FIX.B.9.9`)
- `FIX.C` non attribuée (100 codes, `FIX.C.0.0` à `FIX.C.9.9`)

### Zone `FIX.D` : autodocteur
- `FIX.D.0.0` **repli** : autodocteur : emplacement non précisé

#### Emplacement `FIX.D.1` : exécution
- `FIX.D.1.0` **repli** : exécution : nature non précisée
- `FIX.D.1.1` **verifie** : autodocteur : TetGen dépasse le délai [F, ressource]
- `FIX.D.1.2` **verifie** : autodocteur : TetGen échoue [F, natif]
- `FIX.D.1.3` **non_attribue** : (non attribué)
- `FIX.D.1.4` **non_attribue** : (non attribué)
- `FIX.D.1.5` **non_attribue** : (non attribué)
- `FIX.D.1.6` **non_attribue** : (non attribué)
- `FIX.D.1.7` **non_attribue** : (non attribué)
- `FIX.D.1.8` **non_attribue** : (non attribué)
- `FIX.D.1.9` **non_attribue** : (non attribué)
- `FIX.D.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `FIX.D.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `FIX.D.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `FIX.D.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `FIX.D.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `FIX.D.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `FIX.D.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `FIX.D.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `FIX.E` non attribuée (100 codes, `FIX.E.0.0` à `FIX.E.9.9`)
- `FIX.F` non attribuée (100 codes, `FIX.F.0.0` à `FIX.F.9.9`)
- `FIX.G` non attribuée (100 codes, `FIX.G.0.0` à `FIX.G.9.9`)
- `FIX.H` non attribuée (100 codes, `FIX.H.0.0` à `FIX.H.9.9`)
- `FIX.I` non attribuée (100 codes, `FIX.I.0.0` à `FIX.I.9.9`)
- `FIX.J` non attribuée (100 codes, `FIX.J.0.0` à `FIX.J.9.9`)
- `FIX.K` non attribuée (100 codes, `FIX.K.0.0` à `FIX.K.9.9`)
- `FIX.L` non attribuée (100 codes, `FIX.L.0.0` à `FIX.L.9.9`)
- `FIX.M` non attribuée (100 codes, `FIX.M.0.0` à `FIX.M.9.9`)
- `FIX.N` non attribuée (100 codes, `FIX.N.0.0` à `FIX.N.9.9`)
- `FIX.O` non attribuée (100 codes, `FIX.O.0.0` à `FIX.O.9.9`)
- `FIX.P` non attribuée (100 codes, `FIX.P.0.0` à `FIX.P.9.9`)
- `FIX.Q` non attribuée (100 codes, `FIX.Q.0.0` à `FIX.Q.9.9`)

### Zone `FIX.R` : réparation de surface
- `FIX.R.0.0` **repli** : réparation de surface : emplacement non précisé

#### Emplacement `FIX.R.1` : résultat
- `FIX.R.1.0` **repli** : résultat : nature non précisée
- `FIX.R.1.1` **hypothese** : réparation sans effet [D, geometrie]
- `FIX.R.1.2` **hypothese** : la réparation modifie le volume [S, geometrie]
- `FIX.R.1.3` **hypothese** : échec de PyMeshFix [F, natif]
- `FIX.R.1.4` **non_attribue** : (non attribué)
- `FIX.R.1.5` **non_attribue** : (non attribué)
- `FIX.R.1.6` **non_attribue** : (non attribué)
- `FIX.R.1.7` **non_attribue** : (non attribué)
- `FIX.R.1.8` **non_attribue** : (non attribué)
- `FIX.R.1.9` **non_attribue** : (non attribué)
- `FIX.R.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `FIX.R.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `FIX.R.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `FIX.R.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `FIX.R.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `FIX.R.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `FIX.R.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `FIX.R.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `FIX.S` non attribuée (100 codes, `FIX.S.0.0` à `FIX.S.9.9`)
- `FIX.T` non attribuée (100 codes, `FIX.T.0.0` à `FIX.T.9.9`)
- `FIX.U` non attribuée (100 codes, `FIX.U.0.0` à `FIX.U.9.9`)
- `FIX.V` non attribuée (100 codes, `FIX.V.0.0` à `FIX.V.9.9`)
- `FIX.W` non attribuée (100 codes, `FIX.W.0.0` à `FIX.W.9.9`)
- `FIX.X` non attribuée (100 codes, `FIX.X.0.0` à `FIX.X.9.9`)
- `FIX.Y` non attribuée (100 codes, `FIX.Y.0.0` à `FIX.Y.9.9`)

### Zone `FIX.Z` : non classé
- `FIX.Z.0.0` **repli** : erreur non classée dans : réparation du maillage (mesh_doctor.py, step1_repair.py)
- `FIX.Z.0.1` à `FIX.Z.9.9` réservés (aucun détail dans la zone Z)
