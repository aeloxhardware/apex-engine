# NAT : noyau natif C++ (core/_cpp.py, cpp/)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones
- `NAT.A` non attribuée (100 codes, `NAT.A.0.0` à `NAT.A.9.9`)

### Zone `NAT.B` : construction
- `NAT.B.0.0` **repli** : construction : emplacement non précisé

#### Emplacement `NAT.B.1` : compilation
- `NAT.B.1.0` **repli** : compilation : nature non précisée
- `NAT.B.1.1` **hypothese** : échec de compilation du noyau natif [F, natif]
- `NAT.B.1.2` **non_attribue** : (non attribué)
- `NAT.B.1.3` **non_attribue** : (non attribué)
- `NAT.B.1.4` **non_attribue** : (non attribué)
- `NAT.B.1.5` **non_attribue** : (non attribué)
- `NAT.B.1.6` **non_attribue** : (non attribué)
- `NAT.B.1.7` **non_attribue** : (non attribué)
- `NAT.B.1.8` **non_attribue** : (non attribué)
- `NAT.B.1.9` **non_attribue** : (non attribué)
- `NAT.B.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `NAT.B.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `NAT.B.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `NAT.B.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `NAT.B.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `NAT.B.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `NAT.B.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `NAT.B.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `NAT.C` non attribuée (100 codes, `NAT.C.0.0` à `NAT.C.9.9`)
- `NAT.D` non attribuée (100 codes, `NAT.D.0.0` à `NAT.D.9.9`)

### Zone `NAT.E` : équivalence Python et C++
- `NAT.E.0.0` **repli** : équivalence Python et C++ : emplacement non précisé

#### Emplacement `NAT.E.1` : résultats
- `NAT.E.1.0` **repli** : résultats : nature non précisée
- `NAT.E.1.1` **hypothese** : divergence entre Python et C++ [S, natif]
- `NAT.E.1.2` **hypothese** : repli natif vers Python déclenché [D, natif]
- `NAT.E.1.3` **non_attribue** : (non attribué)
- `NAT.E.1.4` **non_attribue** : (non attribué)
- `NAT.E.1.5` **non_attribue** : (non attribué)
- `NAT.E.1.6` **non_attribue** : (non attribué)
- `NAT.E.1.7` **non_attribue** : (non attribué)
- `NAT.E.1.8` **non_attribue** : (non attribué)
- `NAT.E.1.9` **non_attribue** : (non attribué)
- `NAT.E.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `NAT.E.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `NAT.E.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `NAT.E.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `NAT.E.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `NAT.E.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `NAT.E.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `NAT.E.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `NAT.F` non attribuée (100 codes, `NAT.F.0.0` à `NAT.F.9.9`)
- `NAT.G` non attribuée (100 codes, `NAT.G.0.0` à `NAT.G.9.9`)
- `NAT.H` non attribuée (100 codes, `NAT.H.0.0` à `NAT.H.9.9`)
- `NAT.I` non attribuée (100 codes, `NAT.I.0.0` à `NAT.I.9.9`)
- `NAT.J` non attribuée (100 codes, `NAT.J.0.0` à `NAT.J.9.9`)
- `NAT.K` non attribuée (100 codes, `NAT.K.0.0` à `NAT.K.9.9`)

### Zone `NAT.L` : chargement
- `NAT.L.0.0` **repli** : chargement : emplacement non précisé

#### Emplacement `NAT.L.1` : bibliothèque
- `NAT.L.1.0` **repli** : bibliothèque : nature non précisée
- `NAT.L.1.1` **verifie** : bibliothèque native introuvable [F, natif]
- `NAT.L.1.2` **hypothese** : version de la bibliothèque incompatible [F, natif]
- `NAT.L.1.3` **hypothese** : dépendance système manquante [F, natif]
- `NAT.L.1.4` **non_attribue** : (non attribué)
- `NAT.L.1.5` **non_attribue** : (non attribué)
- `NAT.L.1.6` **non_attribue** : (non attribué)
- `NAT.L.1.7` **non_attribue** : (non attribué)
- `NAT.L.1.8` **non_attribue** : (non attribué)
- `NAT.L.1.9` **non_attribue** : (non attribué)
- `NAT.L.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `NAT.L.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `NAT.L.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `NAT.L.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `NAT.L.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `NAT.L.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `NAT.L.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `NAT.L.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `NAT.M` non attribuée (100 codes, `NAT.M.0.0` à `NAT.M.9.9`)
- `NAT.N` non attribuée (100 codes, `NAT.N.0.0` à `NAT.N.9.9`)
- `NAT.O` non attribuée (100 codes, `NAT.O.0.0` à `NAT.O.9.9`)
- `NAT.P` non attribuée (100 codes, `NAT.P.0.0` à `NAT.P.9.9`)
- `NAT.Q` non attribuée (100 codes, `NAT.Q.0.0` à `NAT.Q.9.9`)
- `NAT.R` non attribuée (100 codes, `NAT.R.0.0` à `NAT.R.9.9`)
- `NAT.S` non attribuée (100 codes, `NAT.S.0.0` à `NAT.S.9.9`)
- `NAT.T` non attribuée (100 codes, `NAT.T.0.0` à `NAT.T.9.9`)
- `NAT.U` non attribuée (100 codes, `NAT.U.0.0` à `NAT.U.9.9`)
- `NAT.V` non attribuée (100 codes, `NAT.V.0.0` à `NAT.V.9.9`)
- `NAT.W` non attribuée (100 codes, `NAT.W.0.0` à `NAT.W.9.9`)
- `NAT.X` non attribuée (100 codes, `NAT.X.0.0` à `NAT.X.9.9`)
- `NAT.Y` non attribuée (100 codes, `NAT.Y.0.0` à `NAT.Y.9.9`)

### Zone `NAT.Z` : non classé
- `NAT.Z.0.0` **repli** : erreur non classée dans : noyau natif C++ (core/_cpp.py, cpp/)
- `NAT.Z.0.1` à `NAT.Z.9.9` réservés (aucun détail dans la zone Z)
