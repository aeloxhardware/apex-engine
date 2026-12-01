# FEL : champ scalaire par la méthode de la chaleur (étape 4, step4_field_solver.py)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones

### Zone `FEL.A` : assemblage du système
- `FEL.A.0.0` **repli** : assemblage du système : emplacement non précisé

#### Emplacement `FEL.A.1` : matrice du Laplacien
- `FEL.A.1.0` **repli** : matrice du Laplacien : nature non précisée
- `FEL.A.1.1` **hypothese** : tétraèdre de volume nul [S, numerique]
- `FEL.A.1.2` **hypothese** : tétraèdre inversé [S, numerique]
- `FEL.A.1.3` **hypothese** : sommets coïncidents [S, geometrie]
- `FEL.A.1.4` **hypothese** : système assemblé inexploitable [F, numerique]
- `FEL.A.1.5` **non_attribue** : (non attribué)
- `FEL.A.1.6` **non_attribue** : (non attribué)
- `FEL.A.1.7` **non_attribue** : (non attribué)
- `FEL.A.1.8` **non_attribue** : (non attribué)
- `FEL.A.1.9` **non_attribue** : (non attribué)

#### Emplacement `FEL.A.2` : conditions aux limites
- `FEL.A.2.0` **repli** : conditions aux limites : nature non précisée
- `FEL.A.2.1` **verifie** : ancrage au plateau impossible : faces de contact absentes [F, geometrie]
- `FEL.A.2.2` **hypothese** : contact avec le plateau vide [F, geometrie]
- `FEL.A.2.3` **non_attribue** : (non attribué)
- `FEL.A.2.4` **non_attribue** : (non attribué)
- `FEL.A.2.5` **non_attribue** : (non attribué)
- `FEL.A.2.6` **non_attribue** : (non attribué)
- `FEL.A.2.7` **non_attribue** : (non attribué)
- `FEL.A.2.8` **non_attribue** : (non attribué)
- `FEL.A.2.9` **non_attribue** : (non attribué)
- `FEL.A.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `FEL.A.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `FEL.A.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `FEL.A.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `FEL.A.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `FEL.A.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `FEL.A.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `FEL.B` non attribuée (100 codes, `FEL.B.0.0` à `FEL.B.9.9`)

### Zone `FEL.C` : champ obtenu
- `FEL.C.0.0` **repli** : champ obtenu : emplacement non précisé

#### Emplacement `FEL.C.1` : valeurs
- `FEL.C.1.0` **repli** : valeurs : nature non précisée
- `FEL.C.1.1` **hypothese** : NaN ou infini dans φ [S, numerique]
- `FEL.C.1.2` **hypothese** : sommets coïncidents avec des φ différents [S, geometrie]
- `FEL.C.1.3` **hypothese** : champ multivalué détecté après coup (gradients retournés entre voisins) [S, geometrie]
- `FEL.C.1.4` **non_attribue** : (non attribué)
- `FEL.C.1.5` **non_attribue** : (non attribué)
- `FEL.C.1.6` **non_attribue** : (non attribué)
- `FEL.C.1.7` **non_attribue** : (non attribué)
- `FEL.C.1.8` **non_attribue** : (non attribué)
- `FEL.C.1.9` **non_attribue** : (non attribué)

#### Emplacement `FEL.C.2` : topologie des isovaleurs
- `FEL.C.2.0` **repli** : topologie des isovaleurs : nature non précisée
- `FEL.C.2.1` **hypothese** : minima ou maxima locaux (îlots) [S, geometrie]
- `FEL.C.2.2` **hypothese** : plateau (gradient proche de zéro) [S, numerique]
- `FEL.C.2.3` **hypothese** : isovaleurs ex æquo sans règle de départage [S, interne]
- `FEL.C.2.4` **non_attribue** : (non attribué)
- `FEL.C.2.5` **non_attribue** : (non attribué)
- `FEL.C.2.6` **non_attribue** : (non attribué)
- `FEL.C.2.7` **non_attribue** : (non attribué)
- `FEL.C.2.8` **non_attribue** : (non attribué)
- `FEL.C.2.9` **non_attribue** : (non attribué)
- `FEL.C.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `FEL.C.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `FEL.C.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `FEL.C.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `FEL.C.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `FEL.C.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `FEL.C.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `FEL.D` non attribuée (100 codes, `FEL.D.0.0` à `FEL.D.9.9`)
- `FEL.E` non attribuée (100 codes, `FEL.E.0.0` à `FEL.E.9.9`)
- `FEL.F` non attribuée (100 codes, `FEL.F.0.0` à `FEL.F.9.9`)
- `FEL.G` non attribuée (100 codes, `FEL.G.0.0` à `FEL.G.9.9`)
- `FEL.H` non attribuée (100 codes, `FEL.H.0.0` à `FEL.H.9.9`)
- `FEL.I` non attribuée (100 codes, `FEL.I.0.0` à `FEL.I.9.9`)
- `FEL.J` non attribuée (100 codes, `FEL.J.0.0` à `FEL.J.9.9`)
- `FEL.K` non attribuée (100 codes, `FEL.K.0.0` à `FEL.K.9.9`)
- `FEL.L` non attribuée (100 codes, `FEL.L.0.0` à `FEL.L.9.9`)
- `FEL.M` non attribuée (100 codes, `FEL.M.0.0` à `FEL.M.9.9`)
- `FEL.N` non attribuée (100 codes, `FEL.N.0.0` à `FEL.N.9.9`)
- `FEL.O` non attribuée (100 codes, `FEL.O.0.0` à `FEL.O.9.9`)
- `FEL.P` non attribuée (100 codes, `FEL.P.0.0` à `FEL.P.9.9`)
- `FEL.Q` non attribuée (100 codes, `FEL.Q.0.0` à `FEL.Q.9.9`)
- `FEL.R` non attribuée (100 codes, `FEL.R.0.0` à `FEL.R.9.9`)

### Zone `FEL.S` : solveur linéaire
- `FEL.S.0.0` **repli** : solveur linéaire : emplacement non précisé

#### Emplacement `FEL.S.1` : solveur direct (spsolve)
- `FEL.S.1.0` **repli** : solveur direct (spsolve) : nature non précisée
- `FEL.S.1.1` **verifie** : échec du solveur direct [F, numerique]
- `FEL.S.1.2` **hypothese** : mémoire insuffisante au solveur direct [F, ressource]
- `FEL.S.1.3` **non_attribue** : (non attribué)
- `FEL.S.1.4` **non_attribue** : (non attribué)
- `FEL.S.1.5` **non_attribue** : (non attribué)
- `FEL.S.1.6` **non_attribue** : (non attribué)
- `FEL.S.1.7` **non_attribue** : (non attribué)
- `FEL.S.1.8` **non_attribue** : (non attribué)
- `FEL.S.1.9` **non_attribue** : (non attribué)

#### Emplacement `FEL.S.2` : gradient conjugué
- `FEL.S.2.0` **repli** : gradient conjugué : nature non précisée
- `FEL.S.2.1` **verifie** : entrée illégale [F, numerique]
- `FEL.S.2.2` **verifie** : non-convergence [F, numerique]
- `FEL.S.2.3` **non_attribue** : (non attribué)
- `FEL.S.2.4` **non_attribue** : (non attribué)
- `FEL.S.2.5` **non_attribue** : (non attribué)
- `FEL.S.2.6` **non_attribue** : (non attribué)
- `FEL.S.2.7` **non_attribue** : (non attribué)
- `FEL.S.2.8` **non_attribue** : (non attribué)
- `FEL.S.2.9` **non_attribue** : (non attribué)

#### Emplacement `FEL.S.3` : préconditionneur ILU
- `FEL.S.3.0` **repli** : préconditionneur ILU : nature non précisée
- `FEL.S.3.1` **verifie** : échec de la factorisation ILU [F, numerique]
- `FEL.S.3.2` **non_attribue** : (non attribué)
- `FEL.S.3.3` **non_attribue** : (non attribué)
- `FEL.S.3.4` **non_attribue** : (non attribué)
- `FEL.S.3.5` **non_attribue** : (non attribué)
- `FEL.S.3.6` **non_attribue** : (non attribué)
- `FEL.S.3.7` **non_attribue** : (non attribué)
- `FEL.S.3.8` **non_attribue** : (non attribué)
- `FEL.S.3.9` **non_attribue** : (non attribué)

#### Emplacement `FEL.S.4` : solveur natif
- `FEL.S.4.0` **repli** : solveur natif : nature non précisée
- `FEL.S.4.1` **hypothese** : solveur natif indisponible, repli sur Python [D, natif]
- `FEL.S.4.2` **hypothese** : solveur natif non convergent, repli sur Python [D, natif]
- `FEL.S.4.3` **non_attribue** : (non attribué)
- `FEL.S.4.4` **non_attribue** : (non attribué)
- `FEL.S.4.5` **non_attribue** : (non attribué)
- `FEL.S.4.6` **non_attribue** : (non attribué)
- `FEL.S.4.7` **non_attribue** : (non attribué)
- `FEL.S.4.8` **non_attribue** : (non attribué)
- `FEL.S.4.9` **non_attribue** : (non attribué)
- `FEL.S.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `FEL.S.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `FEL.S.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `FEL.S.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `FEL.S.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)

### Zone `FEL.T` : temps et résolution
- `FEL.T.0.0` **repli** : temps et résolution : emplacement non précisé

#### Emplacement `FEL.T.1` : durée
- `FEL.T.1.0` **repli** : durée : nature non précisée
- `FEL.T.1.1` **hypothese** : résolution trop fine, calcul très long [D, ressource]
- `FEL.T.1.2` **non_attribue** : (non attribué)
- `FEL.T.1.3` **non_attribue** : (non attribué)
- `FEL.T.1.4` **non_attribue** : (non attribué)
- `FEL.T.1.5` **non_attribue** : (non attribué)
- `FEL.T.1.6` **non_attribue** : (non attribué)
- `FEL.T.1.7` **non_attribue** : (non attribué)
- `FEL.T.1.8` **non_attribue** : (non attribué)
- `FEL.T.1.9` **non_attribue** : (non attribué)
- `FEL.T.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `FEL.T.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `FEL.T.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `FEL.T.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `FEL.T.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `FEL.T.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `FEL.T.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `FEL.T.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `FEL.U` non attribuée (100 codes, `FEL.U.0.0` à `FEL.U.9.9`)
- `FEL.V` non attribuée (100 codes, `FEL.V.0.0` à `FEL.V.9.9`)
- `FEL.W` non attribuée (100 codes, `FEL.W.0.0` à `FEL.W.9.9`)
- `FEL.X` non attribuée (100 codes, `FEL.X.0.0` à `FEL.X.9.9`)
- `FEL.Y` non attribuée (100 codes, `FEL.Y.0.0` à `FEL.Y.9.9`)

### Zone `FEL.Z` : non classé
- `FEL.Z.0.0` **repli** : erreur non classée dans : champ scalaire par la méthode de la chaleur (étape 4, step4_field_solver.py)
- `FEL.Z.0.1` à `FEL.Z.9.9` réservés (aucun détail dans la zone Z)
