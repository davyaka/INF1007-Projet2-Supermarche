# Nos décisions — Davy et Cindy

Ce tableau explique les choix effectivement présents dans le projet au 27 novembre
2026. Les alternatives reprennent les pistes analysées dans nos guides et échanges ;
elles ne constituent pas une comparaison expérimentale de plusieurs modèles.
Les dates d’approbation de l’auxiliaire ne nous ont pas été communiquées : nous
ne les inventons pas.

| Choix | Options envisagées | Choix retenu et justification | Validation par l’auxiliaire (date) |
|---|---|---|---|
| Domaine | Devinettes Pokémon ; juste prix ; supermarché | Jeu de supermarché. Une estimation numérique permet de donner des indices simples et de mêler entrées numériques et catégories. | Non renseignée par l’équipe |
| Données | Jeux Pokémon ; transactions de supermarché | CSV local Supermarket sales : 1 000 lignes, 17 colonnes, aucune cellule manquante ou ligne dupliquée. La licence exacte reste à confirmer à la source. | Non renseignée par l’équipe |
| Cible et entrées | Prix unitaire ; total ; satisfaction | Total avec sept entrées. Quantité, taxe, cogs et revenu sont exclus pour ne pas révéler directement le total. Le prix unitaire reste un indice. | Non renseignée par l’équipe |
| Modèle | Régression linéaire ; arbre ou forêt mentionnés dans l’énoncé | Régression linéaire, pour rester simple. Les catégories sont encodées dans une Pipeline. Un seul modèle appris a été évalué, en plus de la référence moyenne. | Non renseignée par l’équipe |
| Évaluation | Score d’entraînement ; évaluation sur des données séparées | Partage 800/200, graine 42. RMSE sur le test, comparée à DummyRegressor. La RMSE pénalise davantage les grosses erreurs et garde l’unité des montants. | Non renseignée par l’équipe |
| Interface | Tkinter ; Streamlit/Gradio proposés dans l’énoncé | Tkinter et Matplotlib : application locale, widgets adaptés aux types, graphique dans la fenêtre. Les champs suivent le JSON du modèle. | Non renseignée par l’équipe |
| Règles (demande du 10 novembre) | Comparer joueur et modèle au montant réel ; retrouver le prix prédit | Retrouver la prédiction du modèle en trois essais avec indices plus haut/plus bas. Tolérance 5 %, arrondi Decimal au centime ; le montant réel n’intervient pas dans la victoire. | Non renseignée par l’équipe |
| Architecture | Tout écrire dans l’interface ; séparer les responsabilités | Données, modèle, variables, partie et historique dans des modules séparés. Le polymorphisme de valider permet de traiter chaque champ avec la même boucle. | Non renseignée par l’équipe |
| Sauvegardes | Réentraîner à chaque lancement ; charger un modèle existant | Pipeline joblib + JSON. Aucun fit au lancement. Historique CSV, listes et dictionnaires encodés en JSON, mise à jour par identifiant de manche. | Non renseignée par l’équipe |
| Vérifications et aspect final | Vérifier seulement à la main ; tests automatisés et démo | pytest pour la logique et le raccordement ; coverage sur tout src actif ; Actions à chaque push. Palette bleu/turquoise, messages lisibles et avertissement pédagogique. | Non renseignée par l’équipe |

Les décisions peuvent être présentées à l’auxiliaire avec les justifications ci-dessus.
Il reste à inscrire les retours et dates réels de l’équipe, ainsi qu’à confirmer la
licence de la source de téléchargement.
