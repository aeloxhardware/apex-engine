# RUN : orchestration, options d'exécution, progression (main.py, core/runtime.py, core/progress.py)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones
- `RUN.A` non attribuée (100 codes, `RUN.A.0.0` à `RUN.A.9.9`)
- `RUN.B` non attribuée (100 codes, `RUN.B.0.0` à `RUN.B.9.9`)
- `RUN.C` non attribuée (100 codes, `RUN.C.0.0` à `RUN.C.9.9`)
- `RUN.D` non attribuée (100 codes, `RUN.D.0.0` à `RUN.D.9.9`)
- `RUN.E` non attribuée (100 codes, `RUN.E.0.0` à `RUN.E.9.9`)
- `RUN.F` non attribuée (100 codes, `RUN.F.0.0` à `RUN.F.9.9`)
- `RUN.G` non attribuée (100 codes, `RUN.G.0.0` à `RUN.G.9.9`)
- `RUN.H` non attribuée (100 codes, `RUN.H.0.0` à `RUN.H.9.9`)
- `RUN.I` non attribuée (100 codes, `RUN.I.0.0` à `RUN.I.9.9`)
- `RUN.J` non attribuée (100 codes, `RUN.J.0.0` à `RUN.J.9.9`)
- `RUN.K` non attribuée (100 codes, `RUN.K.0.0` à `RUN.K.9.9`)
- `RUN.L` non attribuée (100 codes, `RUN.L.0.0` à `RUN.L.9.9`)

### Zone `RUN.M` : ressources de la machine hôte
- `RUN.M.0.0` **repli** : ressources de la machine hôte : emplacement non précisé

#### Emplacement `RUN.M.1` : mémoire et calcul
- `RUN.M.1.0` **repli** : mémoire et calcul : nature non précisée
- `RUN.M.1.1` **hypothese** : mémoire du processus saturée [F, ressource]
- `RUN.M.1.2` **hypothese** : ordinateur sous-dimensionné pour le modèle [D, ressource]
- `RUN.M.1.3` **non_attribue** : (non attribué)
- `RUN.M.1.4` **non_attribue** : (non attribué)
- `RUN.M.1.5` **non_attribue** : (non attribué)
- `RUN.M.1.6` **non_attribue** : (non attribué)
- `RUN.M.1.7` **non_attribue** : (non attribué)
- `RUN.M.1.8` **non_attribue** : (non attribué)
- `RUN.M.1.9` **non_attribue** : (non attribué)
- `RUN.M.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `RUN.M.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `RUN.M.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `RUN.M.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `RUN.M.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `RUN.M.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `RUN.M.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `RUN.M.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `RUN.N` non attribuée (100 codes, `RUN.N.0.0` à `RUN.N.9.9`)

### Zone `RUN.O` : orchestration du pipeline
- `RUN.O.0.0` **repli** : orchestration du pipeline : emplacement non précisé

#### Emplacement `RUN.O.1` : enchaînement
- `RUN.O.1.0` **repli** : enchaînement : nature non précisée
- `RUN.O.1.1` **hypothese** : étape échouée sans code d'erreur propre [F, interne]
- `RUN.O.1.2` **hypothese** : relance sélective incohérente [S, interne]
- `RUN.O.1.3` **hypothese** : interblocage entre processus ou fils [F, interne]
- `RUN.O.1.4` **non_attribue** : (non attribué)
- `RUN.O.1.5` **non_attribue** : (non attribué)
- `RUN.O.1.6` **non_attribue** : (non attribué)
- `RUN.O.1.7` **non_attribue** : (non attribué)
- `RUN.O.1.8` **non_attribue** : (non attribué)
- `RUN.O.1.9` **non_attribue** : (non attribué)
- `RUN.O.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `RUN.O.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `RUN.O.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `RUN.O.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `RUN.O.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `RUN.O.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `RUN.O.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `RUN.O.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)

### Zone `RUN.P` : progression
- `RUN.P.0.0` **repli** : progression : emplacement non précisé

#### Emplacement `RUN.P.1` : signaux
- `RUN.P.1.0` **repli** : signaux : nature non précisée
- `RUN.P.1.1` **hypothese** : aucun signal de progression depuis trop longtemps [D, interne]
- `RUN.P.1.2` **hypothese** : progression non monotone [D, interne]
- `RUN.P.1.3` **non_attribue** : (non attribué)
- `RUN.P.1.4` **non_attribue** : (non attribué)
- `RUN.P.1.5` **non_attribue** : (non attribué)
- `RUN.P.1.6` **non_attribue** : (non attribué)
- `RUN.P.1.7` **non_attribue** : (non attribué)
- `RUN.P.1.8` **non_attribue** : (non attribué)
- `RUN.P.1.9` **non_attribue** : (non attribué)
- `RUN.P.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `RUN.P.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `RUN.P.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `RUN.P.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `RUN.P.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `RUN.P.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `RUN.P.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `RUN.P.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `RUN.Q` non attribuée (100 codes, `RUN.Q.0.0` à `RUN.Q.9.9`)

### Zone `RUN.R` : options d'exécution
- `RUN.R.0.0` **repli** : options d'exécution : emplacement non précisé

#### Emplacement `RUN.R.1` : options
- `RUN.R.1.0` **repli** : options : nature non précisée
- `RUN.R.1.1` **hypothese** : option d'exécution inconnue [F, entree]
- `RUN.R.1.2` **hypothese** : combinaison d'options incohérente [F, entree]
- `RUN.R.1.3` **hypothese** : état de run introuvable [F, interne]
- `RUN.R.1.4` **non_attribue** : (non attribué)
- `RUN.R.1.5` **non_attribue** : (non attribué)
- `RUN.R.1.6` **non_attribue** : (non attribué)
- `RUN.R.1.7` **non_attribue** : (non attribué)
- `RUN.R.1.8` **non_attribue** : (non attribué)
- `RUN.R.1.9` **non_attribue** : (non attribué)
- `RUN.R.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `RUN.R.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `RUN.R.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `RUN.R.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `RUN.R.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `RUN.R.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `RUN.R.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `RUN.R.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `RUN.S` non attribuée (100 codes, `RUN.S.0.0` à `RUN.S.9.9`)

### Zone `RUN.T` : durée
- `RUN.T.0.0` **repli** : durée : emplacement non précisé

#### Emplacement `RUN.T.1` : étapes longues
- `RUN.T.1.0` **repli** : étapes longues : nature non précisée
- `RUN.T.1.1` **hypothese** : étape anormalement longue sans être en défaut [D, ressource]
- `RUN.T.1.2` **non_attribue** : (non attribué)
- `RUN.T.1.3` **non_attribue** : (non attribué)
- `RUN.T.1.4` **non_attribue** : (non attribué)
- `RUN.T.1.5` **non_attribue** : (non attribué)
- `RUN.T.1.6` **non_attribue** : (non attribué)
- `RUN.T.1.7` **non_attribue** : (non attribué)
- `RUN.T.1.8` **non_attribue** : (non attribué)
- `RUN.T.1.9` **non_attribue** : (non attribué)
- `RUN.T.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `RUN.T.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `RUN.T.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `RUN.T.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `RUN.T.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `RUN.T.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `RUN.T.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `RUN.T.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `RUN.U` non attribuée (100 codes, `RUN.U.0.0` à `RUN.U.9.9`)
- `RUN.V` non attribuée (100 codes, `RUN.V.0.0` à `RUN.V.9.9`)
- `RUN.W` non attribuée (100 codes, `RUN.W.0.0` à `RUN.W.9.9`)
- `RUN.X` non attribuée (100 codes, `RUN.X.0.0` à `RUN.X.9.9`)
- `RUN.Y` non attribuée (100 codes, `RUN.Y.0.0` à `RUN.Y.9.9`)

### Zone `RUN.Z` : non classé
- `RUN.Z.0.0` **repli** : erreur non classée dans : orchestration, options d'exécution, progression (main.py, core/runtime.py, core/progress.py)
- `RUN.Z.0.1` à `RUN.Z.9.9` réservés (aucun détail dans la zone Z)
