# EXP : export du G-code et en-tête chiffré (file_io/)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones
- `EXP.A` non attribuée (100 codes, `EXP.A.0.0` à `EXP.A.9.9`)
- `EXP.B` non attribuée (100 codes, `EXP.B.0.0` à `EXP.B.9.9`)
- `EXP.C` non attribuée (100 codes, `EXP.C.0.0` à `EXP.C.9.9`)
- `EXP.D` non attribuée (100 codes, `EXP.D.0.0` à `EXP.D.9.9`)
- `EXP.E` non attribuée (100 codes, `EXP.E.0.0` à `EXP.E.9.9`)
- `EXP.F` non attribuée (100 codes, `EXP.F.0.0` à `EXP.F.9.9`)

### Zone `EXP.G` : G-code
- `EXP.G.0.0` **repli** : G-code : emplacement non précisé

#### Emplacement `EXP.G.1` : écriture
- `EXP.G.1.0` **repli** : écriture : nature non précisée
- `EXP.G.1.1` **hypothese** : axe hors limites écrit dans le G-code [F, machine]
- `EXP.G.1.2` **hypothese** : longueur de pivot absente [F, rig]
- `EXP.G.1.3` **hypothese** : vitesse invalide [F, entree]
- `EXP.G.1.4` **non_attribue** : (non attribué)
- `EXP.G.1.5` **non_attribue** : (non attribué)
- `EXP.G.1.6` **non_attribue** : (non attribué)
- `EXP.G.1.7` **non_attribue** : (non attribué)
- `EXP.G.1.8` **non_attribue** : (non attribué)
- `EXP.G.1.9` **non_attribue** : (non attribué)
- `EXP.G.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `EXP.G.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `EXP.G.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `EXP.G.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `EXP.G.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `EXP.G.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `EXP.G.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `EXP.G.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)

### Zone `EXP.H` : en-tête chiffré
- `EXP.H.0.0` **repli** : en-tête chiffré : emplacement non précisé

#### Emplacement `EXP.H.1` : chiffrement
- `EXP.H.1.0` **repli** : chiffrement : nature non précisée
- `EXP.H.1.1` **verifie** : paquet de chiffrement absent [F, contrat]
- `EXP.H.1.2` **hypothese** : signature invalide [F, contrat]
- `EXP.H.1.3` **hypothese** : déchiffrement échoué [F, contrat]
- `EXP.H.1.4` **non_attribue** : (non attribué)
- `EXP.H.1.5` **non_attribue** : (non attribué)
- `EXP.H.1.6` **non_attribue** : (non attribué)
- `EXP.H.1.7` **non_attribue** : (non attribué)
- `EXP.H.1.8` **non_attribue** : (non attribué)
- `EXP.H.1.9` **non_attribue** : (non attribué)
- `EXP.H.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `EXP.H.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `EXP.H.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `EXP.H.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `EXP.H.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `EXP.H.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `EXP.H.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `EXP.H.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `EXP.I` non attribuée (100 codes, `EXP.I.0.0` à `EXP.I.9.9`)
- `EXP.J` non attribuée (100 codes, `EXP.J.0.0` à `EXP.J.9.9`)

### Zone `EXP.K` : description de cinématique
- `EXP.K.0.0` **repli** : description de cinématique : emplacement non précisé

#### Emplacement `EXP.K.1` : cohérence
- `EXP.K.1.0` **repli** : cohérence : nature non précisée
- `EXP.K.1.1` **hypothese** : description incohérente avec le profil de machine [F, rig]
- `EXP.K.1.2` **non_attribue** : (non attribué)
- `EXP.K.1.3` **non_attribue** : (non attribué)
- `EXP.K.1.4` **non_attribue** : (non attribué)
- `EXP.K.1.5` **non_attribue** : (non attribué)
- `EXP.K.1.6` **non_attribue** : (non attribué)
- `EXP.K.1.7` **non_attribue** : (non attribué)
- `EXP.K.1.8` **non_attribue** : (non attribué)
- `EXP.K.1.9` **non_attribue** : (non attribué)
- `EXP.K.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `EXP.K.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `EXP.K.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `EXP.K.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `EXP.K.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `EXP.K.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `EXP.K.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `EXP.K.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `EXP.L` non attribuée (100 codes, `EXP.L.0.0` à `EXP.L.9.9`)
- `EXP.M` non attribuée (100 codes, `EXP.M.0.0` à `EXP.M.9.9`)
- `EXP.N` non attribuée (100 codes, `EXP.N.0.0` à `EXP.N.9.9`)
- `EXP.O` non attribuée (100 codes, `EXP.O.0.0` à `EXP.O.9.9`)
- `EXP.P` non attribuée (100 codes, `EXP.P.0.0` à `EXP.P.9.9`)
- `EXP.Q` non attribuée (100 codes, `EXP.Q.0.0` à `EXP.Q.9.9`)
- `EXP.R` non attribuée (100 codes, `EXP.R.0.0` à `EXP.R.9.9`)
- `EXP.S` non attribuée (100 codes, `EXP.S.0.0` à `EXP.S.9.9`)
- `EXP.T` non attribuée (100 codes, `EXP.T.0.0` à `EXP.T.9.9`)
- `EXP.U` non attribuée (100 codes, `EXP.U.0.0` à `EXP.U.9.9`)

### Zone `EXP.V` : visualisation
- `EXP.V.0.0` **repli** : visualisation : emplacement non précisé

#### Emplacement `EXP.V.1` : export
- `EXP.V.1.0` **repli** : export : nature non précisée
- `EXP.V.1.1` **hypothese** : export de visualisation échoué [D, interne]
- `EXP.V.1.2` **non_attribue** : (non attribué)
- `EXP.V.1.3` **non_attribue** : (non attribué)
- `EXP.V.1.4` **non_attribue** : (non attribué)
- `EXP.V.1.5` **non_attribue** : (non attribué)
- `EXP.V.1.6` **non_attribue** : (non attribué)
- `EXP.V.1.7` **non_attribue** : (non attribué)
- `EXP.V.1.8` **non_attribue** : (non attribué)
- `EXP.V.1.9` **non_attribue** : (non attribué)
- `EXP.V.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `EXP.V.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `EXP.V.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `EXP.V.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `EXP.V.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `EXP.V.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `EXP.V.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `EXP.V.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `EXP.W` non attribuée (100 codes, `EXP.W.0.0` à `EXP.W.9.9`)
- `EXP.X` non attribuée (100 codes, `EXP.X.0.0` à `EXP.X.9.9`)
- `EXP.Y` non attribuée (100 codes, `EXP.Y.0.0` à `EXP.Y.9.9`)

### Zone `EXP.Z` : non classé
- `EXP.Z.0.0` **repli** : erreur non classée dans : export du G-code et en-tête chiffré (file_io/)
- `EXP.Z.0.1` à `EXP.Z.9.9` réservés (aucun détail dans la zone Z)
