# GUI : interface TypeScript (dépôt séparé, non relu ici : tout est hypothèse)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones
- `GUI.A` non attribuée (100 codes, `GUI.A.0.0` à `GUI.A.9.9`)
- `GUI.B` non attribuée (100 codes, `GUI.B.0.0` à `GUI.B.9.9`)

### Zone `GUI.C` : communication avec le moteur
- `GUI.C.0.0` **repli** : communication avec le moteur : emplacement non précisé

#### Emplacement `GUI.C.1` : liaison
- `GUI.C.1.0` **repli** : liaison : nature non précisée
- `GUI.C.1.1` **hypothese** : moteur sans réponse [D, interne]
- `GUI.C.1.2` **hypothese** : réponse du moteur invalide [F, contrat]
- `GUI.C.1.3` **non_attribue** : (non attribué)
- `GUI.C.1.4` **non_attribue** : (non attribué)
- `GUI.C.1.5` **non_attribue** : (non attribué)
- `GUI.C.1.6` **non_attribue** : (non attribué)
- `GUI.C.1.7` **non_attribue** : (non attribué)
- `GUI.C.1.8` **non_attribue** : (non attribué)
- `GUI.C.1.9` **non_attribue** : (non attribué)
- `GUI.C.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `GUI.C.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `GUI.C.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `GUI.C.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `GUI.C.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `GUI.C.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `GUI.C.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `GUI.C.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)

### Zone `GUI.D` : diagnostic affiché
- `GUI.D.0.0` **repli** : diagnostic affiché : emplacement non précisé

#### Emplacement `GUI.D.1` : messages d'attente
- `GUI.D.1.0` **repli** : messages d'attente : nature non précisée
- `GUI.D.1.1` **hypothese** : message d'attente fondé sur un simple délai, sans état moteur [D, interne]
- `GUI.D.1.2` **non_attribue** : (non attribué)
- `GUI.D.1.3` **non_attribue** : (non attribué)
- `GUI.D.1.4` **non_attribue** : (non attribué)
- `GUI.D.1.5` **non_attribue** : (non attribué)
- `GUI.D.1.6` **non_attribue** : (non attribué)
- `GUI.D.1.7` **non_attribue** : (non attribué)
- `GUI.D.1.8` **non_attribue** : (non attribué)
- `GUI.D.1.9` **non_attribue** : (non attribué)
- `GUI.D.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `GUI.D.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `GUI.D.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `GUI.D.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `GUI.D.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `GUI.D.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `GUI.D.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `GUI.D.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `GUI.E` non attribuée (100 codes, `GUI.E.0.0` à `GUI.E.9.9`)
- `GUI.F` non attribuée (100 codes, `GUI.F.0.0` à `GUI.F.9.9`)
- `GUI.G` non attribuée (100 codes, `GUI.G.0.0` à `GUI.G.9.9`)
- `GUI.H` non attribuée (100 codes, `GUI.H.0.0` à `GUI.H.9.9`)
- `GUI.I` non attribuée (100 codes, `GUI.I.0.0` à `GUI.I.9.9`)
- `GUI.J` non attribuée (100 codes, `GUI.J.0.0` à `GUI.J.9.9`)
- `GUI.K` non attribuée (100 codes, `GUI.K.0.0` à `GUI.K.9.9`)
- `GUI.L` non attribuée (100 codes, `GUI.L.0.0` à `GUI.L.9.9`)

### Zone `GUI.M` : modèle utilisateur
- `GUI.M.0.0` **repli** : modèle utilisateur : emplacement non précisé

#### Emplacement `GUI.M.1` : import
- `GUI.M.1.0` **repli** : import : nature non précisée
- `GUI.M.1.1` **hypothese** : fichier refusé par l'interface [F, entree]
- `GUI.M.1.2` **non_attribue** : (non attribué)
- `GUI.M.1.3` **non_attribue** : (non attribué)
- `GUI.M.1.4` **non_attribue** : (non attribué)
- `GUI.M.1.5` **non_attribue** : (non attribué)
- `GUI.M.1.6` **non_attribue** : (non attribué)
- `GUI.M.1.7` **non_attribue** : (non attribué)
- `GUI.M.1.8` **non_attribue** : (non attribué)
- `GUI.M.1.9` **non_attribue** : (non attribué)
- `GUI.M.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `GUI.M.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `GUI.M.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `GUI.M.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `GUI.M.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `GUI.M.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `GUI.M.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `GUI.M.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `GUI.N` non attribuée (100 codes, `GUI.N.0.0` à `GUI.N.9.9`)
- `GUI.O` non attribuée (100 codes, `GUI.O.0.0` à `GUI.O.9.9`)
- `GUI.P` non attribuée (100 codes, `GUI.P.0.0` à `GUI.P.9.9`)
- `GUI.Q` non attribuée (100 codes, `GUI.Q.0.0` à `GUI.Q.9.9`)
- `GUI.R` non attribuée (100 codes, `GUI.R.0.0` à `GUI.R.9.9`)
- `GUI.S` non attribuée (100 codes, `GUI.S.0.0` à `GUI.S.9.9`)
- `GUI.T` non attribuée (100 codes, `GUI.T.0.0` à `GUI.T.9.9`)
- `GUI.U` non attribuée (100 codes, `GUI.U.0.0` à `GUI.U.9.9`)
- `GUI.V` non attribuée (100 codes, `GUI.V.0.0` à `GUI.V.9.9`)
- `GUI.W` non attribuée (100 codes, `GUI.W.0.0` à `GUI.W.9.9`)
- `GUI.X` non attribuée (100 codes, `GUI.X.0.0` à `GUI.X.9.9`)
- `GUI.Y` non attribuée (100 codes, `GUI.Y.0.0` à `GUI.Y.9.9`)

### Zone `GUI.Z` : non classé
- `GUI.Z.0.0` **repli** : erreur non classée dans : interface TypeScript (dépôt séparé, non relu ici : tout est hypothèse)
- `GUI.Z.0.1` à `GUI.Z.9.9` réservés (aucun détail dans la zone Z)
