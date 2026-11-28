# Accompagnement IA et correspondance aux cours

Analyse du 18 novembre 2026. Le PDF et sa version Markdown dans ce dossier détaillent chaque fonction du code actif avec lignes, rôle et niveau.

## Pourquoi une aide supplémentaire était utile

Il n'est pas possible de prouver que Davy ou Cindy auraient été incapables de produire un code. Les expressions « hors cours » ci-dessous désignent les API non détaillées dans les supports disponibles, pas une incapacité personnelle.

- Pipeline, ColumnTransformer et OneHotEncoder : assemblage du traitement des catégories avec la régression ; pas de démonstration détaillée trouvée dans les cours disponibles. ChatGPT a proposé cet assemblage pour éviter un encodage incohérent entre entraînement et jeu.
- joblib : sauvegarde d'un objet de modèle et de son prétraitement ; la lecture de fichiers est connue au chapitre 5, mais cette API et ses contraintes de versions demandent une documentation. ChatGPT a créé la sauvegarde et le chargement.
- FigureCanvasTkAgg et gestion des widgets : intégration événementielle non détaillée dans les supports disponibles ; les fonctions objets et graphiques sont connus, mais le raccordement à Tkinter demande des exemples externes. Le raccordement final au modèle a été assisté par ChatGPT. La provenance exacte du code initial de Cindy reste à déclarer par elle.
- Decimal.quantize et ROUND_HALF_UP : les calculs et conditions sont au programme ; l'API d'arrondi monétaire précise demande une documentation. Ne pas attribuer à ChatGPT l'origine initiale du code de Cindy sans sa confirmation.

## Ce qui est bien au programme

- Ch. 2/4/5/6 : conversions, conditions, boucles, listes/dictionnaires, fichiers CSV/JSON, fonctions et annotations.
- Ch. 7 p. PDF 46 : décorateur avec *args/**kwargs ; il serait faux de le déclarer hors cours. wraps et perf_counter sont des adaptations documentées.
- Ch. 12 : pandas read_csv, filtres, NumPy vectorisé, histogramme bins=20 et savefig.
- Ch. 13 p. PDF 36-38 : X/y, LinearRegression, fit et predict ; p. 48-51 : fig/axes. Il serait faux de dire que toute régression ou tout pandas était inaccessible.
- POO : exercices personnels et exigences du Projet 2 ; les originaux ch. 8-11 manquent dans le dossier, donc ne pas inventer des pages de cours.

## Assistance effectivement visible dans ce chat

Codex a créé la structure, les modules données/exploration/modèle/entraînement, des tests associés, les artefacts entraînés, puis le raccordement de l'interface au modèle. Les modules récupérés de Cindy ont ensuite été analysés ; leur assistance initiale éventuelle doit être déclarée par Cindy elle-même.

Vérifications : 32 tests réussis ; sauvegarde/rechargement testés ; exemple réel de prédiction vérifié ; documentation officielle et supports locaux confrontés. Couverture et CI non attestées par ce document. Chaque membre doit relire et pouvoir expliquer l'ensemble du code avant remise.
