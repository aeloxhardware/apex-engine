# NET : TetraNet, maillage natif (tetranet/)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones
- `NET.A` non attribuée (100 codes, `NET.A.0.0` à `NET.A.9.9`)
- `NET.B` non attribuée (100 codes, `NET.B.0.0` à `NET.B.9.9`)
- `NET.C` non attribuée (100 codes, `NET.C.0.0` à `NET.C.9.9`)
- `NET.D` non attribuée (100 codes, `NET.D.0.0` à `NET.D.9.9`)
- `NET.E` non attribuée (100 codes, `NET.E.0.0` à `NET.E.9.9`)

### Zone `NET.F` : fidélité de la coque
- `NET.F.0.0` **repli** : fidélité de la coque : emplacement non précisé

#### Emplacement `NET.F.1` : écart à la surface
- `NET.F.1.0` **repli** : écart à la surface : nature non précisée
- `NET.F.1.1` **verifie** : écart supérieur à 0,1 mm sur la coque [D, geometrie]
- `NET.F.1.2` **verifie** : parois plus fines que la maille [D, geometrie]
- `NET.F.1.3` **non_attribue** : (non attribué)
- `NET.F.1.4` **non_attribue** : (non attribué)
- `NET.F.1.5` **non_attribue** : (non attribué)
- `NET.F.1.6` **non_attribue** : (non attribué)
- `NET.F.1.7` **non_attribue** : (non attribué)
- `NET.F.1.8` **non_attribue** : (non attribué)
- `NET.F.1.9` **non_attribue** : (non attribué)

#### Emplacement `NET.F.2` : arêtes vives
- `NET.F.2.0` **repli** : arêtes vives : nature non précisée
- `NET.F.2.1` **verifie** : protection des arêtes vives non fiable [D, geometrie]
- `NET.F.2.2` **non_attribue** : (non attribué)
- `NET.F.2.3` **non_attribue** : (non attribué)
- `NET.F.2.4` **non_attribue** : (non attribué)
- `NET.F.2.5` **non_attribue** : (non attribué)
- `NET.F.2.6` **non_attribue** : (non attribué)
- `NET.F.2.7` **non_attribue** : (non attribué)
- `NET.F.2.8` **non_attribue** : (non attribué)
- `NET.F.2.9` **non_attribue** : (non attribué)
- `NET.F.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `NET.F.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `NET.F.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `NET.F.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `NET.F.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `NET.F.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `NET.F.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `NET.G` non attribuée (100 codes, `NET.G.0.0` à `NET.G.9.9`)
- `NET.H` non attribuée (100 codes, `NET.H.0.0` à `NET.H.9.9`)
- `NET.I` non attribuée (100 codes, `NET.I.0.0` à `NET.I.9.9`)
- `NET.J` non attribuée (100 codes, `NET.J.0.0` à `NET.J.9.9`)
- `NET.K` non attribuée (100 codes, `NET.K.0.0` à `NET.K.9.9`)
- `NET.L` non attribuée (100 codes, `NET.L.0.0` à `NET.L.9.9`)
- `NET.M` non attribuée (100 codes, `NET.M.0.0` à `NET.M.9.9`)

### Zone `NET.N` : noyau natif
- `NET.N.0.0` **repli** : noyau natif : emplacement non précisé

#### Emplacement `NET.N.1` : disponibilité
- `NET.N.1.0` **repli** : disponibilité : nature non précisée
- `NET.N.1.1` **verifie** : TetraNet demandé mais le noyau natif est absent [F, natif]
- `NET.N.1.2` **non_attribue** : (non attribué)
- `NET.N.1.3` **non_attribue** : (non attribué)
- `NET.N.1.4` **non_attribue** : (non attribué)
- `NET.N.1.5` **non_attribue** : (non attribué)
- `NET.N.1.6` **non_attribue** : (non attribué)
- `NET.N.1.7` **non_attribue** : (non attribué)
- `NET.N.1.8` **non_attribue** : (non attribué)
- `NET.N.1.9` **non_attribue** : (non attribué)
- `NET.N.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `NET.N.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `NET.N.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `NET.N.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `NET.N.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `NET.N.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `NET.N.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `NET.N.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `NET.O` non attribuée (100 codes, `NET.O.0.0` à `NET.O.9.9`)

### Zone `NET.P` : progression
- `NET.P.0.0` **repli** : progression : emplacement non précisé

#### Emplacement `NET.P.1` : signal
- `NET.P.1.0` **repli** : signal : nature non précisée
- `NET.P.1.1` **hypothese** : progression non remontée [D, interne]
- `NET.P.1.2` **non_attribue** : (non attribué)
- `NET.P.1.3` **non_attribue** : (non attribué)
- `NET.P.1.4` **non_attribue** : (non attribué)
- `NET.P.1.5` **non_attribue** : (non attribué)
- `NET.P.1.6` **non_attribue** : (non attribué)
- `NET.P.1.7` **non_attribue** : (non attribué)
- `NET.P.1.8` **non_attribue** : (non attribué)
- `NET.P.1.9` **non_attribue** : (non attribué)
- `NET.P.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `NET.P.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `NET.P.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `NET.P.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `NET.P.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `NET.P.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `NET.P.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `NET.P.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `NET.Q` non attribuée (100 codes, `NET.Q.0.0` à `NET.Q.9.9`)
- `NET.R` non attribuée (100 codes, `NET.R.0.0` à `NET.R.9.9`)
- `NET.S` non attribuée (100 codes, `NET.S.0.0` à `NET.S.9.9`)
- `NET.T` non attribuée (100 codes, `NET.T.0.0` à `NET.T.9.9`)
- `NET.U` non attribuée (100 codes, `NET.U.0.0` à `NET.U.9.9`)
- `NET.V` non attribuée (100 codes, `NET.V.0.0` à `NET.V.9.9`)

### Zone `NET.W` : soudage
- `NET.W.0.0` **repli** : soudage : emplacement non précisé

#### Emplacement `NET.W.1` : sommets
- `NET.W.1.0` **repli** : sommets : nature non précisée
- `NET.W.1.1` **hypothese** : soudage des sommets incomplet [S, geometrie]
- `NET.W.1.2` **non_attribue** : (non attribué)
- `NET.W.1.3` **non_attribue** : (non attribué)
- `NET.W.1.4` **non_attribue** : (non attribué)
- `NET.W.1.5` **non_attribue** : (non attribué)
- `NET.W.1.6` **non_attribue** : (non attribué)
- `NET.W.1.7` **non_attribue** : (non attribué)
- `NET.W.1.8` **non_attribue** : (non attribué)
- `NET.W.1.9` **non_attribue** : (non attribué)
- `NET.W.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `NET.W.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `NET.W.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `NET.W.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `NET.W.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `NET.W.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `NET.W.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `NET.W.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `NET.X` non attribuée (100 codes, `NET.X.0.0` à `NET.X.9.9`)
- `NET.Y` non attribuée (100 codes, `NET.Y.0.0` à `NET.Y.9.9`)

### Zone `NET.Z` : non classé
- `NET.Z.0.0` **repli** : erreur non classée dans : TetraNet, maillage natif (tetranet/)
- `NET.Z.0.1` à `NET.Z.9.9` réservés (aucun détail dans la zone Z)
