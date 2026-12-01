# PAK : contrat moteur et interface (CONTRACT_CHANGES.md, config/schema.py)

Fichier généré par `scripts/gen_error_codes.py`. Ne pas modifier.
Légende : **verifie** (existe dans le code), **hypothese**, **repli** (non précisé), **reserve**, **non_attribue**.

## Zones
- `PAK.A` non attribuée (100 codes, `PAK.A.0.0` à `PAK.A.9.9`)
- `PAK.B` non attribuée (100 codes, `PAK.B.0.0` à `PAK.B.9.9`)
- `PAK.C` non attribuée (100 codes, `PAK.C.0.0` à `PAK.C.9.9`)
- `PAK.D` non attribuée (100 codes, `PAK.D.0.0` à `PAK.D.9.9`)
- `PAK.E` non attribuée (100 codes, `PAK.E.0.0` à `PAK.E.9.9`)
- `PAK.F` non attribuée (100 codes, `PAK.F.0.0` à `PAK.F.9.9`)
- `PAK.G` non attribuée (100 codes, `PAK.G.0.0` à `PAK.G.9.9`)
- `PAK.H` non attribuée (100 codes, `PAK.H.0.0` à `PAK.H.9.9`)
- `PAK.I` non attribuée (100 codes, `PAK.I.0.0` à `PAK.I.9.9`)
- `PAK.J` non attribuée (100 codes, `PAK.J.0.0` à `PAK.J.9.9`)
- `PAK.K` non attribuée (100 codes, `PAK.K.0.0` à `PAK.K.9.9`)
- `PAK.L` non attribuée (100 codes, `PAK.L.0.0` à `PAK.L.9.9`)

### Zone `PAK.M` : messages
- `PAK.M.0.0` **repli** : messages : emplacement non précisé

#### Emplacement `PAK.M.1` : format
- `PAK.M.1.0` **repli** : format : nature non précisée
- `PAK.M.1.1` **hypothese** : message mal formé [F, contrat]
- `PAK.M.1.2` **hypothese** : champ obligatoire absent [F, contrat]
- `PAK.M.1.3` **hypothese** : code d'erreur inconnu de l'interface [D, contrat]
- `PAK.M.1.4` **non_attribue** : (non attribué)
- `PAK.M.1.5` **non_attribue** : (non attribué)
- `PAK.M.1.6` **non_attribue** : (non attribué)
- `PAK.M.1.7` **non_attribue** : (non attribué)
- `PAK.M.1.8` **non_attribue** : (non attribué)
- `PAK.M.1.9` **non_attribue** : (non attribué)
- `PAK.M.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `PAK.M.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `PAK.M.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `PAK.M.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `PAK.M.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `PAK.M.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `PAK.M.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `PAK.M.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `PAK.N` non attribuée (100 codes, `PAK.N.0.0` à `PAK.N.9.9`)
- `PAK.O` non attribuée (100 codes, `PAK.O.0.0` à `PAK.O.9.9`)

### Zone `PAK.P` : paramètres
- `PAK.P.0.0` **repli** : paramètres : emplacement non précisé

#### Emplacement `PAK.P.1` : validation
- `PAK.P.1.0` **repli** : validation : nature non précisée
- `PAK.P.1.1` **hypothese** : paramètre absent du schéma [F, entree]
- `PAK.P.1.2` **hypothese** : valeur de paramètre hors plage [F, entree]
- `PAK.P.1.3` **non_attribue** : (non attribué)
- `PAK.P.1.4` **non_attribue** : (non attribué)
- `PAK.P.1.5` **non_attribue** : (non attribué)
- `PAK.P.1.6` **non_attribue** : (non attribué)
- `PAK.P.1.7` **non_attribue** : (non attribué)
- `PAK.P.1.8` **non_attribue** : (non attribué)
- `PAK.P.1.9` **non_attribue** : (non attribué)
- `PAK.P.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `PAK.P.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `PAK.P.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `PAK.P.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `PAK.P.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `PAK.P.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `PAK.P.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `PAK.P.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `PAK.Q` non attribuée (100 codes, `PAK.Q.0.0` à `PAK.Q.9.9`)
- `PAK.R` non attribuée (100 codes, `PAK.R.0.0` à `PAK.R.9.9`)
- `PAK.S` non attribuée (100 codes, `PAK.S.0.0` à `PAK.S.9.9`)
- `PAK.T` non attribuée (100 codes, `PAK.T.0.0` à `PAK.T.9.9`)
- `PAK.U` non attribuée (100 codes, `PAK.U.0.0` à `PAK.U.9.9`)

### Zone `PAK.V` : versions
- `PAK.V.0.0` **repli** : versions : emplacement non précisé

#### Emplacement `PAK.V.1` : numéros de version
- `PAK.V.1.0` **repli** : numéros de version : nature non précisée
- `PAK.V.1.1` **hypothese** : version du contrat incompatible [F, contrat]
- `PAK.V.1.2` **hypothese** : version d'Apex absente [D, contrat]
- `PAK.V.1.3` **non_attribue** : (non attribué)
- `PAK.V.1.4` **non_attribue** : (non attribué)
- `PAK.V.1.5` **non_attribue** : (non attribué)
- `PAK.V.1.6` **non_attribue** : (non attribué)
- `PAK.V.1.7` **non_attribue** : (non attribué)
- `PAK.V.1.8` **non_attribue** : (non attribué)
- `PAK.V.1.9` **non_attribue** : (non attribué)
- `PAK.V.2` emplacement non attribué (10 codes, `.2.0` à `.2.9`)
- `PAK.V.3` emplacement non attribué (10 codes, `.3.0` à `.3.9`)
- `PAK.V.4` emplacement non attribué (10 codes, `.4.0` à `.4.9`)
- `PAK.V.5` emplacement non attribué (10 codes, `.5.0` à `.5.9`)
- `PAK.V.6` emplacement non attribué (10 codes, `.6.0` à `.6.9`)
- `PAK.V.7` emplacement non attribué (10 codes, `.7.0` à `.7.9`)
- `PAK.V.8` emplacement non attribué (10 codes, `.8.0` à `.8.9`)
- `PAK.V.9` emplacement non attribué (10 codes, `.9.0` à `.9.9`)
- `PAK.W` non attribuée (100 codes, `PAK.W.0.0` à `PAK.W.9.9`)
- `PAK.X` non attribuée (100 codes, `PAK.X.0.0` à `PAK.X.9.9`)
- `PAK.Y` non attribuée (100 codes, `PAK.Y.0.0` à `PAK.Y.9.9`)

### Zone `PAK.Z` : non classé
- `PAK.Z.0.0` **repli** : erreur non classée dans : contrat moteur et interface (CONTRACT_CHANGES.md, config/schema.py)
- `PAK.Z.0.1` à `PAK.Z.9.9` réservés (aucun détail dans la zone Z)
