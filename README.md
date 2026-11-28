# Le juste ticket : devine le prix en trois essais

[![Tests Python](https://github.com/davyaka/INF1007-Projet2-Supermarche/actions/workflows/tests.yml/badge.svg)](https://github.com/davyaka/INF1007-Projet2-Supermarche/actions/workflows/tests.yml)

**Projet 2 d’INF1007 — Davy et Cindy**

On a choisi de faire un petit jeu autour des achats au supermarché. On décrit
une transaction, le modèle estime son montant total, puis le joueur a trois
essais pour retrouver cette estimation. Après une erreur, il reçoit un indice :
le montant à trouver est plus haut ou plus bas.

Le prix à trouver est **le total prédit par le modèle**, arrondi au centime.
Ce n’est pas le prix unitaire saisi et ce n’est pas forcément le vrai total du CSV.
Une réponse à **±5 %** de la cible est acceptée. Cette tolérance est une règle du
jeu, pas une mesure de confiance du modèle. Une saisie invalide ne retire pas de chance.

![Aperçu du jeu](docs/images/interface.png)

## Installer et lancer

Nous utilisons **Python 3.14**. Les versions des bibliothèques sont fixées dans
`requirements.txt` pour garder le modèle sauvegardé compatible. Tkinter doit être
disponible avec Python ; `python -m tkinter` permet de le vérifier.

Depuis la racine du dépôt, sous Windows :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.main
```

Sous Linux/macOS, utiliser `.venv/bin/python` à la place. Sur certaines installations
Linux, le paquet système `python3-tk` est nécessaire pour ouvrir la fenêtre.

Le modèle est déjà dans `modeles/ticket.joblib`, avec `metadonnees.json`.
Il est chargé au lancement : **le jeu ne réentraîne pas le modèle et n’appelle
aucun service d’IA en ligne**. Le CSV n’est pas nécessaire pour jouer avec le modèle fourni.

## Comment jouer

1. Remplir les sept caractéristiques et cliquer sur **Commencer une partie**.
2. Proposer un montant. Les caractéristiques restent verrouillées pendant la manche.
3. Utiliser les indices pour les essais suivants. La cible reste la même.
4. À la victoire ou après trois erreurs, le prix est révélé et on peut recommencer.

L’onglet **Mes essais** montre les propositions ; la cible n’apparaît qu’à la fin.
L’onglet **Historique** relit les manches sauvegardées. Les prix des manches actives
y restent masqués. L’historique local n’est pas envoyé sur GitHub.

Exemple de situation : prix unitaire `50`, catégorie `Food and beverages`, client
`Member`, succursale `A`, paiement `Cash`, heure `13`, jour `samedi`.
Avec le modèle fourni, la cible est **292,03**. Rejouer exactement la même situation
donne le même résultat : il n’y a pas de tirage aléatoire du prix pendant le jeu.

## Nos données

Nous travaillons avec `supermarket_sales - Sheet1.csv` : **1 000 transactions,
17 colonnes**, trois succursales et des dates du 1er janvier au 30 mars 2019.
Nous n’avons trouvé aucune valeur manquante ni ligne entièrement dupliquée.
Les villes du fichier sont Yangon, Mandalay et Naypyitaw. Il ne contient pas de
noms ou d’adresses de personnes ; l’identifiant de facture n’entre pas dans le modèle.

La référence de provenance conservée pour ce fichier est
[Supermarket sales, Aung Pyae, sur Kaggle](https://www.kaggle.com/datasets/aungpyaeap/supermarket-sales).
**La licence exacte reste à confirmer sur la source de téléchargement** : la page
n’a pas pu être consultée lors de notre dernière vérification. Nous ne lui attribuons
donc pas une licence inventée. Le CSV a été versionné dans l’historique existant du
projet ; les règles `.gitignore` ne retirent pas un fichier déjà suivi.

Pour recréer les résultats si le CSV manque : le télécharger depuis sa source,
extraire le fichier et le placer soit à la racine sous son nom actuel, soit dans
`donnees/supermarket_sales.csv`. Vérifier les conditions de redistribution avant
de publier une autre copie. Le fichier ne précise pas sa devise : nous affichons
des **unités monétaires**, sans les présenter comme des dollars canadiens.

| Entrée | Valeurs acceptées dans le modèle fourni |
|---|---|
| Prix unitaire | De 10,08 à 99,96, nombre fini |
| Catégorie | Electronic accessories, Fashion accessories, Food and beverages, Health and beauty, Home and lifestyle, Sports and travel |
| Type de client | Member ou Normal |
| Succursale | A, B ou C |
| Paiement | Cash, Credit card ou Ewallet |
| Heure | Entier de 10 à 20 |
| Jour | lundi, mardi, mercredi, jeudi, vendredi, samedi ou dimanche |

Les champs sont construits à partir des métadonnées JSON. Les catégories sont
encodées avant la régression. Les dates du CSV sont lues au format **mois/jour/année**.

## Entraînement et résultats

Nous avons retenu une régression linéaire pour garder un modèle simple et explicable.
Le partage réserve **800 lignes à l’entraînement et 200 au test**, avec
`random_state=42`. Le prétraitement est ajusté uniquement sur les 800 lignes.
`Pipeline` garde ensemble `OneHotEncoder`, `ColumnTransformer` et `LinearRegression`.

On ne donne pas la quantité au modèle : dans ce fichier,
`Total = prix unitaire × quantité × 1,05`. Fournir prix et quantité reviendrait à
donner presque la réponse. Taxe, `cogs` et revenu brut sont exclus pour la même raison.

| Mesure sur les 200 lignes de test | Résultat |
|---|---:|
| RMSE du modèle | **188,35** |
| RMSE de la référence (moyenne du train) | **255,75** |
| Montant toujours prédit par la référence | 319,2399 |

La RMSE du modèle est environ **26,4 % plus faible** que celle de la référence.
Ce n’est pas un taux de réussite de 73,6 %. Les grosses erreurs pèsent davantage
dans cette métrique, qui reste exprimée dans l’unité des montants.
Nous calculons aussi la RMSE avec NumPy, sans boucle, et un test la compare à
celle de scikit-learn. Le décorateur `chronometrer` mesure la durée de l’entraînement :
c’est notre utilisation d’un outil du chapitre 7.

Pour reproduire l’entraînement ou l’exploration, avec le CSV présent :

```powershell
python -m src.entrainer
python -m src.exploration
```

Ces commandes s’utilisent avec le Python de votre environnement virtuel.
L’entraînement réécrit le modèle et le JSON ; `separation.json` conserve les indices
train/test. `manches_test.csv`, généré localement, n’est pas chargé automatiquement
par l’interface.

![Répartition des montants](graphiques/exploration_total.png)

La moyenne des 1 000 totaux (322,97) dépasse la médiane (253,85) : plusieurs gros
achats tirent la distribution vers la droite. Nous n’avons pas supprimé ces lignes
uniquement parce que leurs montants sont élevés.

## Organisation du code

| Fichier | Rôle |
|---|---|
| `src/donnees.py` | Lire, vérifier et préparer le CSV |
| `src/exploration.py` | Enregistrer l’histogramme exploratoire |
| `src/modele.py` | Entraîner, sauvegarder, charger et interroger le modèle |
| `src/entrainer.py` | Effectuer le partage, l’évaluation et créer les métadonnées |
| `src/variables.py` | Classes de validation numériques et catégorielles |
| `src/jeu.py` | Trois essais, arrondis, indices et victoire/défaite |
| `src/historique.py` | Enregistrer et relire les manches en CSV |
| `src/interface.py` | Interface Tkinter et graphique intégré |
| `src/main.py` | Point d’entrée du jeu |
| `tests/` | Cas usuels, limites et erreurs |

`VariableNumerique` et `VariableCategorielle` héritent de `Variable` et redéfinissent
`valider`. L’interface contient un modèle, une partie, un historique et les variables :
c’est la composition. La logique du jeu est séparée des widgets pour être testable.
L’ancienne copie `src/interface_sauvegarde.py` est conservée comme sauvegarde ; elle
ne doit pas servir à lancer le jeu et est exclue du calcul de couverture.

## Tests, couverture et GitHub Actions

```powershell
python -m pytest -q
python -m coverage run -m pytest -q
python -m coverage report
python -m coverage html
```

Dernière mesure locale du **27 novembre 2026 : 43 cas de test réussis, couverture
globale de 60,1 %**. Le périmètre comprend tout le code actif de `src`, y compris
l’interface, l’exploration et les points d’entrée. Seule l’ancienne sauvegarde
`interface_sauvegarde.py` est exclue. Les tests de logique ne couvrent pas tout le
placement des widgets ; aucun seuil minimum de couverture n’est imposé dans l’énoncé.

Le détail versionné est dans [docs/COUVERTURE.txt](docs/COUVERTURE.txt).
L’installation a aussi été vérifiée dans un environnement virtuel neuf et une
copie indépendante des sources : les mêmes 43 cas passent sans le CSV de production.
`coverage html` produit aussi `htmlcov/index.html` sur votre poste.
Le workflow [Tests Python](https://github.com/davyaka/INF1007-Projet2-Supermarche/actions/workflows/tests.yml)
lance les mêmes tests à chaque push et pull request. Il publie la synthèse dans
le résumé de l’exécution et conserve le rapport HTML/XML dans l’artefact
`couverture-tests`. Le badge en haut reflète le résultat réel de GitHub.

## Limites et usage de l’IA

La quantité cachée rend les prédictions assez incertaines. Les données viennent
d’une période courte et de trois succursales : ce jeu ne permet pas de fixer un
vrai prix commercial. La tolérance de 5 % sert seulement à jouer. L’historique
masque le prix dans la fenêtre, mais n’est pas chiffré sur le disque.

Nous avons utilisé ChatGPT/Codex pour nous aider sur le code et son intégration,
notamment le prétraitement, la sauvegarde du modèle, les tests et le raccordement
de l’interface. Les usages et vérifications sont détaillés dans
[JOURNAL_IA.md](JOURNAL_IA.md). Chaque membre doit pouvoir expliquer le code remis.

Les choix et leurs raisons figurent dans [DECISIONS.md](DECISIONS.md).
Les validations de l’auxiliaire ne sont pas déclarées obtenues si leurs dates ne
nous ont pas été communiquées. Les guides PDF dans `docs/` sont des supports de
préparation datés ; en cas de différence, le code actuel et ce README font référence.

## Documentation consultée

- [pandas : lire et manipuler un tableau](https://pandas.pydata.org/docs/user_guide/10min.html)
- [scikit-learn : Pipeline et ColumnTransformer](https://scikit-learn.org/stable/modules/compose.html)
- [scikit-learn : OneHotEncoder](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.OneHotEncoder.html)
- [scikit-learn : sauvegarder un modèle](https://scikit-learn.org/stable/model_persistence.html)
- [Python : Tkinter](https://docs.python.org/3/library/tkinter.html)
- [Matplotlib : intégrer une figure dans Tkinter](https://matplotlib.org/stable/gallery/user_interfaces/embedding_in_tk_sgskip.html)
- [GitHub : tester un projet Python avec Actions](https://docs.github.com/en/actions/tutorials/build-and-test-code/python)
