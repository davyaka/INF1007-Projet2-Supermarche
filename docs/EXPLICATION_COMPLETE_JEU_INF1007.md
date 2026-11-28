
## Devine le prix en trois essais

Guide complet du jeu, des données et du code - Davy et Cindy - INF1007

État du code analysé : 18 novembre 2026. Ce document décrit le programme réellement présent dans votre dépôt, puis explique les notions qui le composent. Il ne remplace ni le code ni une validation par l’auxiliaire.

### La phrase à retenir

Vous saisissez les caractéristiques d’une transaction. Une régression linéaire estime son montant total. Cette estimation devient un prix secret que vous devez retrouver en trois propositions valides, avec une tolérance de 5 % et des indices plus haut / plus bas.

### Trois nombres à ne pas confondre

| Nombre | Signification |
|---|---|
| Total réel | Valeur de la colonne Total dans le CSV : elle sert à entraîner et à évaluer le modèle. |
| Prédiction brute | Nombre calculé par le modèle pour les sept caractéristiques saisies. |
| Cible du jeu | Prédiction arrondie au centime ; c’est ce que le joueur doit retrouver. |

L’utilisateur ne doit donc pas retrouver un prix catalogue ni nécessairement le vrai total historique. Le modèle ne prédit pas un article nommé : le fichier contient des familles de produits, pas des produits précis.

### Comment utiliser ce guide

Les parties 1 à 8 expliquent le fonctionnement et les réglages. Les parties 9 à 12 relient le projet aux cours et documentent l’aide de l’IA. La partie 13 parcourt chaque fonction du code actif avec ses lignes et son niveau. La fin rassemble les tests, les limites, les questions d’oral et les sources.


## 1. Démarrer et jouer, étape par étape

Ouvrir dans VS Code le dossier INF1007-Projet2-Supermarche, puis Terminal > Nouveau terminal. Le terminal doit être situé à la racine du dépôt, là où se trouvent README.md, src et modeles.

```python
python -m pip install -r requirements.txt
python -m src.main
```

Pour jouer, les deux fichiers ticket.joblib et metadonnees.json doivent être présents dans modeles/. Le CSV n’est pas relu au lancement du jeu : il sert à l’entraînement séparé. Le programme fonctionne localement, sans demander une prédiction à ChatGPT ni à un serveur.

### Dans l’onglet Jeu

1. Remplir les sept caractéristiques. Les listes déroulantes imposent les catégories apprises ; les deux champs numériques imposent des intervalles. Les jours sont en français. Utiliser le point pour les décimales, par exemple 50.5.

2. Cliquer sur Commencer une partie. L’application valide les champs, appelle le modèle une seule fois, arrondit la cible et enregistre la manche. Les caractéristiques et le bouton de démarrage sont alors verrouillés : le prix ne peut pas changer entre les essais.

3. Saisir une proposition et cliquer sur Proposer. Une proposition valide consomme une chance. Une proposition invalide produit un message sans consommer de chance. Après une erreur, lire l’indice et recommencer en tenant compte des essais précédents.

4. Après une victoire ou trois erreurs, le résultat et le prix secret sont révélés. Le bouton Proposer est désactivé ; les caractéristiques et Commencer une partie redeviennent disponibles. Modifier les champs puis recommencer pour une nouvelle situation.

### Pourquoi la même situation donne-t-elle le même prix ?

La prédiction est déterministe pour un modèle chargé et des entrées identiques. Recommencer avec exactement les mêmes sept valeurs reproduit normalement le même prix. Pour changer de prix, il faut changer la situation ; aucune transaction aléatoire n’est actuellement tirée automatiquement.


## 2. Toutes les règles de victoire

| Règle | Valeur actuelle et conséquence |
|---|---|
| Nombre d’essais | 3 propositions valides au maximum. Le quatrième essai est refusé par Partie. |
| Arrondi | Decimal, ROUND_HALF_UP et précision 0.01 pour la cible et chaque proposition. |
| Tolérance | max(0.01, arrondi(cible × 0.05)). La différence absolue doit être inférieure ou égale à cette tolérance. |
| Indice | Victoire vérifiée en premier ; sinon proposition plus petite : « plus élevé » ; plus grande : « plus bas ». |
| Fin | GAGNE dès une bonne proposition ; PERDU après trois erreurs. La cible est alors incluse dans le résultat. |
| Propositions | Zéro autorisé ; montant négatif, vide, texte non numérique, NaN et infini refusés. |
| Score | Pas de score cumulatif, pas de classement et pas de difficulté réglable dans le code actuel. |

Exemple réel vérifié : prix unitaire 50, Food and beverages, Member, A, Cash, heure 13, samedi. Le modèle chargé prédit 292.0296988810851. La cible du jeu est 292.03 et la tolérance 14.60 : la zone gagnante est de 277.43 à 306.63 inclus.

Proposition 200 : le prix est plus élevé et il reste deux essais. Proposition 350 : le prix est plus bas et il reste un essai. Proposition 290 : victoire. Si les trois réponses restent hors zone, la partie est perdue et 292.03 est révélé.

La tolérance de 5 % est une règle ludique. Ce n’est ni la précision du modèle ni un intervalle de confiance. Elle est actuellement codée dans jeu.py ; le JSON contient aussi une valeur descriptive, mais changer seulement le JSON ne change pas cette règle.

Decimal évite de comparer directement des approximations binaires de montants au centime. Exemple : des float comme 0.1 ne sont pas toujours représentés exactement. Decimal reçoit une chaîne et applique une règle d’arrondi explicite.


## 3. Les trois onglets et la mémoire du jeu

### Jeu

L’onglet Jeu rassemble les caractéristiques, le bouton Commencer une partie, la proposition, le bouton Proposer, le message et l’accès à l’historique. La fenêtre demandée fait 850 × 800 pixels ; l’apparence dépend aussi de l’écran et de l’échelle Windows.

### Simulation

Dans le code actuel, cet onglet est un graphique des propositions de la même partie, et non un deuxième formulaire de simulation indépendant. Pendant la manche, seuls les essais sont tracés. À la fin, une ligne horizontale indique la cible. Le graphique est effacé au démarrage suivant.

### Historique

L’onglet lit historique_parties.csv, situé à la racine du dépôt. Il affiche date, mode, essais utilisés, état et prix à trouver. Une ligne EN_COURS affiche « Secret ». Les autres lignes peuvent afficher la cible. L’onglet se rafraîchit à son ouverture et via Actualiser l’historique.

Le fichier contient id_manche, horodatage, mode, entrees, prediction_brute, cible, tolerance, propositions, indices, essais_utilises et etat. Les listes et dictionnaires sont convertis en texte JSON dans certaines cellules CSV. Au chargement, ces cellules redeviennent des listes et dictionnaires ; les autres champs lus par csv restent principalement des chaînes.

uuid4 fournit un identifiant à chaque manche ; datetime.now().isoformat(timespec="seconds") enregistre l’heure locale du poste. Historique.ajouter relit le fichier, remplace la ligne ayant le même identifiant ou en ajoute une, puis réécrit le fichier : cela évite une ligne supplémentaire à chaque essai.

Fermer l’application ne reprend pas automatiquement une manche active. Sa ligne peut rester EN_COURS dans l’historique. Le prix est secret dans l’interface, mais écrit en clair dans le fichier : ce projet ne met pas en place une protection anti-triche.


## 4. D’où viennent les données ?

Source candidate documentée dans le projet : Supermarket sales, attribué à Aung Pyae sur Kaggle, https://www.kaggle.com/datasets/aungpyaeap/supermarket-sales . Le CSV local est nommé supermarket_sales - Sheet1.csv. La page n’a pas été récupérable lors de cette analyse : le fichier seul ne prouve ni son auteur initial, ni sa licence, ni le caractère réel ou synthétique des transactions.

À vérifier sur la page d’origine ou votre historique de téléchargement avant remise : lien exact, auteur, description, licence et droit de redistribution. Le dépôt ignore le CSV et les manches dérivées dans l’attente de cette confirmation. « Trouvé sur Kaggle » ne suffit pas à établir une licence.

| Propriété vérifiée dans le fichier local | Valeur |
|---|---|
| Dimensions | 1 000 observations et 17 colonnes |
| Période | 1er janvier au 30 mars 2019, dates interprétées mois/jour/année |
| Succursales et villes | A : Yangon ; B : Mandalay ; C : Naypyitaw |
| Qualité de base | Aucune valeur manquante ; aucune ligne entièrement dupliquée ; identifiants de facture distincts |
| Heures | De 10 h à 20 h |
| Montants | Prix unitaire 10.08 à 99.96 ; total 10.6785 à 1042.65 ; quantités 1 à 10 |

Une ligne représente une transaction rattachée à une famille de produits. Il n’y a ni nom de produit, ni photo, ni inventaire détaillé, ni panier contenant plusieurs familles décrites ligne par ligne. Les villes correspondent au Myanmar ; la devise n’est pas écrite dans le CSV. Le symbole $ de l’interface est donc une convention d’affichage non validée comme devise source.

Le fichier contient un genre et un identifiant de facture, mais pas de nom, courriel ou adresse personnelle dans les colonnes. Ces deux colonnes ne sont pas utilisées pour la prédiction. Les données historiques ne permettent pas à elles seules une prévision commerciale fiable pour un autre pays ou une autre année.


## 5. Les 17 colonnes, une par une

| Colonne CSV | Signification et rôle |
|---|---|
| Invoice ID | Identifiant de facture ; exclu, ce n’est pas une caractéristique généralisable. |
| Branch | Succursale A/B/C ; entrée succursale. |
| City | Ville ; exclue car redondante avec Branch dans ce fichier. |
| Customer type | Member ou Normal ; entrée type_client. |
| Gender | Female ou Male ; non utilisé. |
| Product line | Famille de produits ; entrée categorie. |
| Unit price | Prix d’une unité ; entrée prix_unitaire, pas le prix à deviner. |
| Quantity | Nombre d’unités ; caché et exclu du modèle. |
| Tax 5% | Taxe de 5 % ; exclue car elle révèle le total. |
| Total | Montant taxe comprise ; cible réelle pour apprentissage et évaluation. |
| Date | Date au format mois/jour/année ; transformée en jour_semaine. |
| Time | Heure au format HH:MM ; seule l’heure entière devient heure. |
| Payment | Cash/Credit card/Ewallet ; entrée paiement. |
| cogs | Dans ce fichier, prix × quantité ; exclu car révélateur. |
| gross margin percentage | Constante environ 4.761905 ; aucune variation utile. |
| gross income | Égal à Tax 5% dans le fichier ; exclu. |
| Rating | Note entre 4 et 10 ; non utilisée. |

Relations observées : cogs = Unit price × Quantity ; Tax 5% = gross income = 0.05 × cogs ; Total = 1.05 × Unit price × Quantity. Fournir les deux facteurs du total ou ses dérivés comptables rendrait la prédiction presque triviale. Leur exclusion est un choix du problème, pas un oubli de données.


## 6. Toutes les entrées et catégories autorisées

### prix_unitaire - Prix unitaire

Type numerique. Minimum inclus : 10.08 ; maximum inclus : 99.96. Le nombre doit être fini et dans cet intervalle.

### categorie - Categorie

Type catégoriel. Valeurs exactes à conserver dans le code : Electronic accessories, Fashion accessories, Food and beverages, Health and beauty, Home and lifestyle, Sports and travel.

### type_client - Type client

Type catégoriel. Valeurs exactes à conserver dans le code : Member, Normal.

### succursale - Succursale

Type catégoriel. Valeurs exactes à conserver dans le code : A, B, C.

### paiement - Paiement

Type catégoriel. Valeurs exactes à conserver dans le code : Cash, Credit card, Ewallet.

### heure - Heure

Type entier. Minimum inclus : 10.00 ; maximum inclus : 20.00. Une décimale non entière comme 13.5 est refusée.

### jour_semaine - Jour semaine

Type catégoriel. Valeurs exactes à conserver dans le code : dimanche, jeudi, lundi, mardi, mercredi, samedi, vendredi.

Ces domaines viennent du JSON sauvegardé, construit à partir des 800 lignes d’entraînement. L’interface les utilise pour créer les widgets et les objets de validation ; ModeleTicket.predire les revérifie. Les valeurs visibles d’une liste ne sont pas traduites automatiquement : le modèle attend les chaînes exactes.


## 7. Les six familles de produits expliquées

| Valeur exacte | Traduction | Nombre de lignes |
|---|---|---|
| Electronic accessories | Accessoires électroniques | 170 |
| Fashion accessories | Accessoires de mode | 178 |
| Food and beverages | Alimentation et boissons | 174 |
| Health and beauty | Santé et beauté | 152 |
| Home and lifestyle | Maison et vie quotidienne | 160 |
| Sports and travel | Sport et voyage | 166 |

Les traductions expliquent les familles ; elles ne créent pas une liste d’articles réellement présents. Par exemple, la famille alimentation pourrait évoquer le lait, mais le CSV ne dit pas qu’une transaction porte précisément sur du lait.

| Autre catégorie | Sens |
|---|---|
| Member / Normal | Client membre / client ordinaire, selon les libellés du fichier. |
| Cash | Paiement en espèces. |
| Credit card | Carte de crédit. |
| Ewallet | Portefeuille électronique. |
| A / B / C | Succursales, pas catégories de prix. |
| lundi à dimanche | Jour calculé à partir de Date. L’ordre dans le JSON est alphabétique, sans importance pour la sélection. |

Une catégorie n’est pas automatiquement une cause du prix : un coefficient appris décrit une association dans ce jeu de données. Par exemple, la différence entre moyens de paiement ne démontre pas qu’un moyen de paiement change le prix.


## 8. Comment le modèle apprend et prédit

1. JeuDeDonnees charge et contrôle le CSV. preparer convertit dates/heures, nettoie les espaces des catégories et construit les sept entrées plus total. X est un tableau de caractéristiques et y une colonne de montants. Les données brutes restent conservées séparément.

2. train_test_split avec test_size=0.2 et random_state=42 mélange et partage les lignes : 800 pour apprendre, 200 pour évaluer. La graine fixe permet de reproduire le partage avec les mêmes données et versions. La graine ne signifie pas que le prix est tiré au hasard pendant le jeu.

3. OneHotEncoder convertit les cinq entrées catégorielles en indicateurs numériques. drop="first" conserve une catégorie de référence par groupe. Les catégories présentes produisent ici 16 indicateurs, auxquels s’ajoutent prix et heure, soit 18 colonnes transformées. handle_unknown="ignore" protège le transformateur, mais l’API du jeu refuse les catégories inconnues avant cette étape.

4. ColumnTransformer applique cet encodage aux catégories et transmet les deux nombres tels quels. Pipeline assemble ce prétraitement et LinearRegression. fit ajuste à la fois les catégories et les coefficients sur l’entraînement uniquement ; predict réutilise exactement ces transformations.

```python
total_estime = constante + somme(coefficient_i * caracteristique_i)
```

Cette formule est une explication mathématique, pas le code qui calcule manuellement les coefficients. scikit-learn ajuste les poids pour réduire la somme des erreurs au carré sur les exemples d’apprentissage. La relation est additive et ne modélise pas automatiquement toutes les interactions entre variables.

5. DummyRegressor(strategy="mean") prédit toujours 319.2399, moyenne du train. Il donne une référence minimale. Les deux modèles sont évalués sur les mêmes 200 lignes réservées.

6. Le modèle et les métadonnées sont sauvegardés. Au jeu, les sept valeurs sont transformées en DataFrame d’une ligne, puis predict renvoie un tableau d’une valeur. Le code en extrait un float. La cible est arrondie ensuite par Partie, pas par l’entraînement.


## 9. Résultats, réglages et fichiers

| Paramètre | Valeur actuelle |
|---|---|
| Modèle | Régression linéaire, paramètres sklearn par défaut |
| Partage | 80 % train / 20 % test ; graine 42 |
| RMSE modèle | 188.3489456812794 |
| RMSE référence | 255.74643971340345 |
| Gain relatif de RMSE | Environ 26.4 % ; ce n’est pas un taux de bonnes réponses |
| Prédictions test non positives | 0 sur 200 |
| Validation des nombres | Valeurs finies, bornes issues du train ; heure entière |
| Jeu | 3 essais ; ±5 % ; arrondi au centime ; minimum de tolérance 0.01 |
| Exploration | Histogramme 20 intervalles ; image 9 × 5 pouces, 150 dpi |
| Fenêtre / graphique | 850 × 800 pixels ; Figure 8 × 4 pouces, 100 dpi |

RMSE = racine de la moyenne des carrés des erreurs. Exemple : erreurs 0 et 4 donnent sqrt((0²+4²)/2) = sqrt(8). Le calcul NumPy et celui de scikit-learn coïncident ici. La RMSE est en unités monétaires ; ce n’est pas l’erreur absolue moyenne ni une marge de confiance.

La quantité cachée explique une part importante de l’incertitude. Le modèle peut battre une moyenne fixe sans produire un total exact pour chaque transaction. Des combinaisons autorisées de champs peuvent aussi être rares ou absentes de l’entraînement.

| Fichier | Contenu et usage |
|---|---|
| ticket.joblib | Pipeline entraînée, chargée une fois au lancement. |
| metadonnees.json | Domaines des champs, métriques, noms, graine, versions, règles descriptives. |
| separation.json | Indices train/test, pour contrôler la séparation. |
| manches_test.csv | 200 situations réservées et leurs valeurs ; non chargé automatiquement par l’interface actuelle. |
| historique_parties.csv | Sauvegarde des manches utilisateur ; n’entraîne pas le modèle. |
| exploration_total.png | Distribution des 1 000 totaux, moyenne et médiane. |


## 10. Architecture et circulation des données

```python
ENTRAINEMENT (commande separee)
CSV -> donnees.py -> X et y -> partage train/test
    -> modele.py : Pipeline.fit(train)
    -> evaluation sur test -> joblib + JSON

JEU (python -m src.main)
main.py -> InterfaceJeu -> charge joblib + JSON
    -> champs -> Variable.valider -> ModeleTicket.predire
    -> Partie.demarrer(prediction) -> trois propositions
    -> resultat + graphique + Historique.ajouter
```

Composition : InterfaceJeu contient un ModeleTicket, une Partie, un Historique et un dictionnaire d’objets Variable. Héritage : VariableNumerique et VariableCategorielle héritent de Variable et redéfinissent valider. Polymorphisme : une seule boucle appelle variable.valider sans connaître sa classe concrète.

Encapsulation : _cible, _essais, _etat, _pipeline et autres noms précédés de _ sont des attributs internes par convention. Python n’en interdit pas physiquement l’accès. informations() expose seulement les données utiles à la sauvegarde ; l’interface ne doit pas les afficher pendant une manche.

Séparation des responsabilités : le modèle prédit ; Partie décide de la victoire ; Historique lit et écrit ; InterfaceJeu affiche et orchestre. main crée la fenêtre et lance mainloop. Aucun import de src.entrainer ne réentraîne automatiquement, grâce à la garde __name__.


## 11. Ce que tes cours enseignent vraiment

Les PDF disponibles ont été extraits en entier pour rechercher leurs objectifs, exemples et bilans : chapitre 2 (108 pages PDF), exercices du chapitre 3 (4), chapitre 4 (141), chapitre 5 (107), chapitre 6 (120), chapitre 7 (83), chapitre 12 (116), chapitre 13 (65), préparation TP4 (5). Les compteurs imprimés de certaines diapositives diffèrent du nombre physique de pages ; les références ci-dessous utilisent les pages PDF.

| Support | Correspondance vérifiée |
|---|---|
| Ch. 2, p. 3-4 et 105 | Types, conversions, chaînes, comparaisons, conditions et boucles : fondations des saisies et indices. |
| Exercices ch. 3, p. 1-4 | Calculs et formatage numériques : montants et arrondis simples. |
| Ch. 4, p. 3-4 et 137 | Listes, dictionnaires, ensembles, compréhensions et copies : essais, enregistrements, colonnes requises. |
| Ch. 5, p. 3-4 et 104 ; TP5 | with, CSV, JSON, os et chemins : lecture des données et historique. |
| Ch. 6, p. 3-4 et 116-117 | Fonctions, paramètres, return, gardes, docstrings et annotations. |
| Ch. 7, p. 33-46 et 71-80 | Fonctions objets, lambda, décorateurs, *args/**kwargs, imports. |
| Ch. 12, p. 18, 22, 35-37 et 43-60 | NumPy vectorisé, hist, savefig, pandas read_csv, filtres et regroupements. |
| Ch. 13, p. 35-38 et 48-51 | X/y, LinearRegression, fit, predict, DataFrame une ligne, fig/axes et fonctions de graphiques. |

Les originaux des chapitres 1, 8, 9, 10 et 11 ne sont pas présents dans le dossier analysé. POO exos.py contient Article/Panier et Projection : constructeurs, état, méthodes spéciales et exemples de méthodes. Il s’agit d’exercices personnels, dont certains comportent des erreurs, pas d’une preuve que chaque détail de POO a été enseigné ainsi.

L’énoncé du Projet 2 attribue les exceptions/tests à ch. 8 et la POO à ch. 9-11. Le chapitre 7 annonce également pytest et abstractmethod. Leur présence dans le parcours est attestée, mais la profondeur exacte des chapitres manquants ne peut pas être vérifiée ici.


## 12. Aide de ChatGPT : explication honnête

On ne peut pas conclure « nous étions incapables de faire cela » simplement parce qu’un code paraît long. Le critère utilisé ici est : notion explicitement présente dans les supports, adaptation nécessitant la documentation, ou intégration plus avancée non détaillée dans les supports disponibles. Les deux membres restent responsables de comprendre tout code remis.

| Niveau | Lecture à donner |
|---|---|
| A - Fondations du cours | Vous êtes censés pouvoir expliquer et adapter ce code : conditions, listes, fonctions, CSV/JSON, calculs, pandas simple, fit/predict et graphiques. |
| B - Adaptation avec documentation | Les briques sont connues, mais l’API ou leur combinaison demande une recherche : dates pandas, paramètres de validation, fixtures, types de widgets. |
| C - Intégration avancée assistée | Pipeline/ColumnTransformer/OneHotEncoder, joblib, Decimal précis et FigureCanvasTkAgg : aucune mise en œuvre détaillée trouvée dans les supports disponibles. Assistance IA et vérification documentaire justifiées. |

Contrairement à l’hypothèse du premier plan, pandas n’est pas totalement hors cours : il est au chapitre 12. LinearRegression, fit et predict figurent bien au chapitre 13. Le décorateur n’est pas non plus hors programme : la page PDF 46 du chapitre 7 en donne un exemple. On ne doit donc pas les déclarer « impossibles avec nos connaissances ».

Formulation possible, à personnaliser honnêtement : « Nous avons utilisé ChatGPT pour proposer et assembler le prétraitement catégoriel, la Pipeline et le chargement joblib. Ces API ne sont pas détaillées dans les supports que nous avions. Nous avons vérifié les résultats par des tests et étudié le trajet des données. Les fonctions, conditions, fichiers et bases de fit/predict viennent du cours. »

Dans cet historique de chat, l’aide de Codex est établie pour la structure, donnees.py, exploration.py, modele.py, entrainer.py, des tests associés, puis le raccordement de l’interface au modèle. Les fichiers jeu/variables/historique/interface ont été récupérés du travail de Cindy puis modifiés en partie ici ; leur auteur initial exact et les outils qu’elle a utilisés ne sont pas déductibles du texte des fichiers. Compléter le journal avec sa déclaration réelle.

Le fichier ACCOMPAGNEMENT_IA_ET_COURS.md dans docs reprend ce classement, les raisons d’assistance et les vérifications. Ce n’est pas une excuse dispensant d’expliquer le code : c’est une trace d’apprentissage et d’utilisation transparente de l’IA.


## 13. Lire le code : les conventions communes

Les explications qui suivent couvrent chaque fonction ou méthode du code actif. Les lignes sont celles des fichiers au moment de la génération ; elles changeront si vous éditez le code. Les extraits sont courts, parfois discontinus quand le corps est long : lire aussi le fichier complet dans VS Code.

| Écriture | Ce que vous devez pouvoir expliquer |
|---|---|
| self.attribut | État conservé dans l’objet entre deux appels. |
| def / return / None | Définition ; valeur renvoyée ; absence de valeur utile. |
| if / elif / else | Choisir un chemin selon des booléens. |
| raise / try / except | Signaler une erreur ; intercepter un type précis au bon niveau. |
| with open(...) | Fermer le fichier même en cas d’exception. |
| dict / list / tuple / set | Enregistrement nommé ; séquence mutable ; séquence fixe ; ensemble sans doublons. |
| copy() | Nouvel objet de premier niveau ; pas une copie profonde automatique. |
| -> float / str / None | Annotation informative, pas conversion ni validation automatique. |
| command=self.commencer | Transmettre une fonction au widget ; ne pas l’exécuter immédiatement. |
| if __name__ == "__main__" | Lancer le point d’entrée uniquement lorsque le module est exécuté. |

Un module est un fichier Python ; src est un paquet grâce à __init__.py. import numpy as np crée un alias ; from src.modele import ModeleTicket récupère un nom. Les bibliothèques ne sont pas des services distants : leurs fonctions s’exécutent sur votre machine.


## Code expliqué - donnees.py

### chemin_csv - lignes 21 à 30

Niveau : A/B - ch. 5. Construit deux emplacements possibles avec os.path.join. La boucle retourne le premier fichier existant ; si aucun ne convient, FileNotFoundError indique quoi fournir. Cela permet de conserver le CSV ancien à la racine ou de le ranger dans donnees/.

```python
 21  def chemin_csv() -> str:
 22      """Renvoie le chemin du CSV ; lève FileNotFoundError si aucun fichier n'existe."""
 23      candidats = [
 24          os.path.join(RACINE, "donnees", "supermarket_sales.csv"),
 25          os.path.join(RACINE, "supermarket_sales - Sheet1.csv"),
 26      ]
 27      for chemin in candidats:
 28          if os.path.isfile(chemin):
 29              return chemin
 30      raise FileNotFoundError("CSV introuvable : placer supermarket_sales.csv dans donnees/.")
```

### JeuDeDonnees.__init__ - lignes 36 à 40

Niveau : A - POO, ch. 6. Mémorise le chemin et initialise les deux tables à None. None signifie que les données ne sont pas encore chargées/préparées ; aucune lecture n’est faite ici.

```python
 36      def __init__(self, chemin: str) -> None:
 37          """Mémorise le chemin reçu sans ouvrir le fichier ; ne renvoie rien."""
 38          self._chemin = chemin
 39          self._brutes: pd.DataFrame | None = None
 40          self._preparees: pd.DataFrame | None = None
```

### JeuDeDonnees.charger - lignes 42 à 55

Niveau : A/B - ch. 4-5, 12. Vérifie le fichier, l’ouvre avec with et utf-8-sig, puis pd.read_csv construit le tableau. La différence de deux ensembles trouve les colonnes obligatoires absentes. Un tableau vide est refusé ; les copies retournées limitent les modifications externes.

```python
 42      def charger(self) -> pd.DataFrame:
 43          """Charge le CSV et renvoie une copie ; lève FileNotFoundError ou ValueError."""
 44          if not os.path.isfile(self._chemin):
 45              raise FileNotFoundError(f"Fichier introuvable : {self._chemin}")
 46          with open(self._chemin, encoding="utf-8-sig", newline="") as fichier:
 47              donnees = pd.read_csv(fichier)
 48          manquantes = sorted(set(COLONNES_REQUISES) - set(donnees.columns))
 49          if manquantes:
 50              raise ValueError(f"Colonnes absentes : {', '.join(manquantes)}")
 51          if donnees.empty:
 52              raise ValueError("Le fichier ne contient aucune transaction.")
 53          self._brutes = donnees
 54          self._preparees = None
 55          return donnees.copy()
```

### JeuDeDonnees.bilan - lignes 57 à 66

Niveau : A/B - ch. 4, 6, 12. Une garde refuse l’appel avant charger. Le dictionnaire retourné rassemble lignes, colonnes, cellules manquantes et doublons. isna produit un masque et les sommes comptent les cellules vraies ; duplicated marque les lignes répétées.

```python
 57      def bilan(self) -> dict:
 58          """Renvoie dimensions, valeurs manquantes et doublons ; échoue avant charger()."""
 59          if self._brutes is None:
 60              raise ValueError("Charger les données avant de demander leur bilan.")
 61          return {
 62              "lignes": len(self._brutes),
 63              "colonnes": len(self._brutes.columns),
 64              "valeurs_manquantes": int(self._brutes.isna().sum().sum()),
 65              "doublons": int(self._brutes.duplicated().sum()),
 66          }
```

### JeuDeDonnees.preparer - lignes 68 à 104

Niveau : B - ch. 12 + documentation pandas. Travaille sur une copie. Contrôle les valeurs obligatoires, convertit prix/total, refuse nombres non finis ou non positifs, vérifie et nettoie les catégories. to_datetime exige les formats mois/jour/année et HH:MM ; dt.hour retire les minutes ; day_of_week vaut 0 pour lundi. Une correspondance transforme ce numéro en jour français. Le nouveau DataFrame contient exactement les sept entrées et total.

```python
 68      def preparer(self) -> pd.DataFrame:
 69          """Renvoie sept entrées et total ; lève ValueError si les données sont invalides.
 70
 71          Les dates sont au format mois/jour/année. Aucun encodage appris ni aucune
 72          normalisation n'est ajusté ici : cela appartiendra au modèle entraîné.
 73          """
 74          if self._brutes is None:
    # ... extrait intermediaire omis ...
 97              "type_client": d["Customer type"],
 98              "succursale": d["Branch"],
 99              "paiement": d["Payment"],
100              "heure": heures.dt.hour,
101              "jour_semaine": dates.dt.day_of_week.map(dict(enumerate(JOURS))),
102              "total": d["Total"],
103          })
104          return self._preparees.copy()
```

### JeuDeDonnees.separer_entrees_cible - lignes 106 à 113

Niveau : A/B - ch. 13 p. 36. Sépare les colonnes X et y avec une sélection explicite. X est un DataFrame à sept colonnes ; y une Series. Ce n’est pas encore la séparation des observations entre train et test. La garde exige preparer avant cet appel.

```python
106      def separer_entrees_cible(self) -> tuple[pd.DataFrame, pd.Series]:
107          """Renvoie X et y copiés ; lève ValueError avant preparer().
108
109          Cette séparation des colonnes n'est pas le partage entraînement/test.
110          """
111          if self._preparees is None:
112              raise ValueError("Préparer les données avant de séparer X et y.")
113          return self._preparees[ENTREES].copy(), self._preparees["total"].copy()
```

### JeuDeDonnees.__str__ - lignes 115 à 118

Niveau : A - POO et formatage. Méthode spéciale __str__ : construit et renvoie une description lisible de l’objet. Elle ne change pas l’état et facilite print(objet).

```python
115      def __str__(self) -> str:
116          """Renvoie un résumé du jeu et de son état de chargement."""
117          taille = "non chargé" if self._brutes is None else f"{len(self._brutes)} transactions"
118          return f"JeuDeDonnees({taille})"
```


## Code expliqué - exploration.py

### creer_histogramme - lignes 11 à 41

Niveau : A/B - ch. 12-13. Crée fig/axes, regroupe les totaux en 20 intervalles et trace moyenne/médiane comme repères. Ajoute titre, axes, légende et grille. savefig écrit l’image ; finally ferme la figure même si l’écriture échoue.

```python
 11  def creer_histogramme(totaux: pd.Series, chemin_image: str) -> None:
 12      """Enregistre l'histogramme des totaux préparés dans chemin_image.
 13
 14      Ne renvoie rien. Les totaux doivent être numériques, finis et non vides,
 15      comme ceux validés par JeuDeDonnees. Une erreur d'écriture lève OSError.
 16      """
 17      # Un histogramme regroupe les montants dans des intervalles.
    # ... extrait intermediaire omis ...
 34      axes.set_axisbelow(True)
 35      figure.tight_layout()
 36
 37      # Sauvegarder l'image pour le rapport et la présentation orale.
 38      try:
 39          figure.savefig(chemin_image, dpi=150)
 40      finally:
 41          plt.close(figure)
```

### main - lignes 44 à 54

Niveau : A - réutilisation. Charge et prépare les données, crée le dossier graphiques avec os.makedirs, construit le chemin et appelle creer_histogramme. Les calculs sont séparés du print qui annonce le fichier.

```python
 44  def main() -> None:
 45      """Charge le CSV et crée le graphique ; propage les erreurs de données/fichier."""
 46      jeu = JeuDeDonnees(chemin_csv())
 47      jeu.charger()
 48      donnees = jeu.preparer()
 49
 50      dossier = os.path.join(RACINE, "graphiques")
 51      os.makedirs(dossier, exist_ok=True)
 52      chemin_image = os.path.join(dossier, "exploration_total.png")
 53      creer_histogramme(donnees["total"], chemin_image)
 54      print(f"Graphique enregistré : {chemin_image}")
```


## Code expliqué - modele.py

### chronometrer - lignes 22 à 31

Niveau : A/B - ch. 7 p. 46. Reçoit une fonction et retourne enveloppe. Le chronomètre commence avant l’appel et la durée s’affiche après ; le résultat original est renvoyé. wraps conserve notamment le nom et la docstring. Le décorateur enrichit entrainer sans y mélanger le chronométrage.

```python
 22  def chronometrer(fonction):
 23      """Décore une fonction en affichant sa durée ; conserve résultat et exceptions."""
 24      @wraps(fonction)
 25      def enveloppe(*args, **kwargs):
 26          """Transmet les arguments, renvoie le résultat et affiche le temps écoulé."""
 27          debut = perf_counter()
 28          resultat = fonction(*args, **kwargs)
 29          print(f"Durée de {fonction.__name__} : {perf_counter() - debut:.3f} s")
 30          return resultat
 31      return enveloppe
```

### rmse_numpy - lignes 34 à 42

Niveau : A/B - ch. 12 + formule expliquée. Convertit les listes/Series en tableaux float. Vérifie dimensions identiques, non-vacuité et nombres finis. Soustraction, carré, moyenne et racine opèrent sur le tableau complet sans boucle Python. float transforme le résultat NumPy en nombre Python.

```python
 34  def rmse_numpy(reels, predictions) -> float:
 35      """Renvoie la RMSE vectorisée ; lève ValueError sur tableaux invalides."""
 36      reels = np.asarray(reels, dtype=float)
 37      predictions = np.asarray(predictions, dtype=float)
 38      if reels.ndim != 1 or reels.shape != predictions.shape or reels.size == 0:
 39          raise ValueError("Deux listes non vides de même taille sont nécessaires.")
 40      if not np.isfinite(reels).all() or not np.isfinite(predictions).all():
 41          raise ValueError("Les montants doivent être finis.")
 42      return float(np.sqrt(np.mean((reels - predictions) ** 2)))
```

### creer_pipeline - lignes 45 à 51

Niveau : C - intégration sklearn. Construit le ColumnTransformer : une branche encode les cinq catégories, l’autre transmet deux nombres. La Pipeline enchaîne preparation puis regression. Aucun apprentissage n’a lieu à cette création ; il aura lieu au fit. Cette composition évite de réencoder différemment les saisies du jeu.

```python
 45  def creer_pipeline() -> Pipeline:
 46      """Renvoie un prétraitement et une régression non entraînés."""
 47      preparation = ColumnTransformer([
 48          ("categories", OneHotEncoder(handle_unknown="ignore", drop="first"), CATEGORIELLES),
 49          ("nombres", "passthrough", NUMERIQUES),
 50      ])
 51      return Pipeline([("preparation", preparation), ("regression", LinearRegression())])
```

### ModeleTicket.__init__ - lignes 57 à 60

Niveau : A - POO. Initialise une Pipeline absente et un dictionnaire vide de métadonnées. Le modèle n’est ni entraîné ni chargé. Les attributs _ sont internes par convention.

```python
 57      def __init__(self) -> None:
 58          """Initialise un modèle vide, sans entraînement ni ouverture de fichier."""
 59          self._pipeline: Pipeline | None = None
 60          self._metadonnees: dict = {}
```

### ModeleTicket.entrainer - lignes 63 à 68

Niveau : A/C - fit du ch. 13, Pipeline avancée. Crée une Pipeline locale puis appelle fit avec les colonnes ENTREES dans le bon ordre. Après réussite, la conserve et réinitialise les métadonnées. @chronometrer ajoute l’affichage de durée sans changer le résultat, ici None.

```python
 63      def entrainer(self, entrees: pd.DataFrame, cible: pd.Series) -> None:
 64          """Ajuste la Pipeline sur l'entraînement reçu ; propage les erreurs sklearn."""
 65          pipeline = creer_pipeline()
 66          pipeline.fit(entrees[ENTREES], cible)
 67          self._pipeline = pipeline
 68          self._metadonnees = {}
```

### ModeleTicket.sauvegarder - lignes 70 à 78

Niveau : A/C - ch. 5, joblib avancé. Refuse l’absence de modèle. Ouvre un fichier binaire wb pour joblib.dump et un fichier texte w pour json.dump. ensure_ascii=False conserve les accents ; indent=2 rend le JSON lisible ; allow_nan=False refuse NaN. Les dossiers doivent déjà exister.

```python
 70      def sauvegarder(self, chemin_modele: str, chemin_json: str, metadonnees: dict) -> None:
 71          """Écrit le modèle et son JSON ; lève ValueError si non entraîné, OSError sinon."""
 72          if self._pipeline is None:
 73              raise ValueError("Le modèle n'est pas entraîné.")
 74          with open(chemin_modele, "wb") as fichier:
 75              joblib.dump(self._pipeline, fichier)
 76          with open(chemin_json, "w", encoding="utf-8") as fichier:
 77              json.dump(metadonnees, fichier, ensure_ascii=False, indent=2, allow_nan=False)
 78          self._metadonnees = metadonnees
```

### ModeleTicket.charger - lignes 80 à 93

Niveau : A/C - ch. 5, joblib avancé. Vérifie les deux fichiers, recharge la Pipeline binaire et le dictionnaire JSON, puis les place dans l’objet. Il ne lance aucun fit. joblib contient un objet Python : ne charger qu’un fichier de confiance et garder les versions documentées.

```python
 80      def charger(self, chemin_modele: str, chemin_json: str) -> None:
 81          """Charge les fichiers du projet ; lève FileNotFoundError s'ils manquent.
 82
 83          Charger uniquement des modèles de confiance, avec les versions documentées.
 84          """
 85          for chemin in [chemin_modele, chemin_json]:
 86              if not os.path.isfile(chemin):
 87                  raise FileNotFoundError(f"Fichier du modèle absent : {chemin}")
 88          with open(chemin_modele, "rb") as fichier:
 89              pipeline = joblib.load(fichier)
 90          with open(chemin_json, encoding="utf-8") as fichier:
 91              metadonnees = json.load(fichier)
 92          self._pipeline = pipeline
 93          self._metadonnees = metadonnees
```

### ModeleTicket.predire - lignes 95 à 125

Niveau : B/C - validation du cours, contrat sklearn. Parcourt le contrat JSON. Les catégories doivent appartenir aux choix ; les nombres sont convertis, vérifiés finis et bornés, et l’heure doit être entière. Construit ensuite un DataFrame d’une ligne, appelle predire_lot et extrait le premier résultat. Une estimation non positive est refusée pour ne pas démarrer une manche impossible.

```python
 95      def predire(self, entrees: dict) -> float:
 96          """Renvoie le total brut d'une situation ; lève ValueError si saisie invalide.
 97
 98          La validation suit les métadonnées. Sans métadonnées, cette méthode échoue :
 99          pendant l'évaluation, utiliser predire_lot sur les lignes de test.
100          """
101          if not self._metadonnees:
    # ... extrait intermediaire omis ...
118                      if not valeur.is_integer():
119                          raise ValueError(f"Un entier est requis pour {nom}.")
120                      valeur = int(valeur)
121              valeurs[nom] = valeur
122          resultat = float(self.predire_lot(pd.DataFrame([valeurs]))[0])
123          if not np.isfinite(resultat) or resultat <= 0:
124              raise ValueError("Estimation non positive : choisir une autre situation.")
125          return resultat
```

### ModeleTicket.predire_lot - lignes 127 à 131

Niveau : A/B - ch. 13. Après une garde, appelle predict sur les colonnes ordonnées de toutes les lignes. Renvoie un tableau NumPy. Cette voie sert à évaluer tout le test, sans supprimer les observations hors bornes d’interface et sans arrondir les erreurs.

```python
127      def predire_lot(self, entrees: pd.DataFrame) -> np.ndarray:
128          """Renvoie les estimations brutes ; lève ValueError avant entraînement/chargement."""
129          if self._pipeline is None:
130              raise ValueError("Charger ou entraîner le modèle avant de prédire.")
131          return self._pipeline.predict(entrees[ENTREES])
```

### ModeleTicket.__str__ - lignes 133 à 135

Niveau : A - POO et formatage. Méthode spéciale __str__ : construit et renvoie une description lisible de l’objet. Elle ne change pas l’état et facilite print(objet).

```python
133      def __str__(self) -> str:
134          """Renvoie le type du modèle et son état."""
135          return f"ModeleTicket(régression linéaire, prêt={self._pipeline is not None})"
```

Constantes : NUMERIQUES contient prix_unitaire et heure. CATEGORIELLES est une compréhension qui garde les autres noms de ENTREES : notion de collections du chapitre 4. L’ordre explicite des colonnes évite de mélanger les caractéristiques.


## Code expliqué - entrainer.py

### creer_metadonnees - lignes 19 à 42

Niveau : B - ch. 4-5, 12. Parcourt les noms d’entrée et décrit chaque champ. Les nombres obtiennent min/max du train ; les catégories les valeurs uniques triées du train. Le dictionnaire final inclut métriques, versions et réglages descriptifs. Ces informations créent les champs de l’interface.

```python
 19  def creer_metadonnees(x_train: pd.DataFrame, resultats: dict) -> dict:
 20      """Renvoie le contrat JSON issu de l'entraînement, avec métriques et versions."""
 21      variables = []
 22      for nom in ENTREES:
 23          variable = {"nom": nom, "libelle": nom.replace("_", " ").capitalize()}
 24          if nom in NUMERIQUES:
 25              variable.update({
    # ... extrait intermediaire omis ...
 35          "colonnes": ENTREES, "variables": variables,
 36          "modele": "LinearRegression", "graine": 42, "fraction_test": 0.2,
 37          "metrique": "RMSE", "resultats": resultats,
 38          "versions": {"python": platform.python_version(), "scikit-learn": sklearn.__version__,
 39                       "numpy": np.__version__, "pandas": pd.__version__, "joblib": joblib.__version__},
 40          "jeu": {"essais_maximum": 3, "tolerance_relative_proposee": 0.05,
 41                  "cible_du_jeu": "prédiction du modèle arrondie au centime"},
 42      }
```

### main - lignes 45 à 87

Niveau : B/C - assemblage complet. Charge les données, sépare 800/200, entraîne la Pipeline et la référence, prédit le test, compare les RMSE NumPy et sklearn. Écrit joblib, métadonnées, indices et manches réservées. Le train seul apprend les catégories et coefficients ; les scores viennent du test. Ce main s’exécute uniquement sur commande.

```python
 45  def main() -> None:
 46      """Entraîne, évalue et sauvegarde ; propage les erreurs de données ou de fichiers."""
 47      jeu = JeuDeDonnees(chemin_csv())
 48      jeu.charger()
 49      jeu.preparer()
 50      x, y = jeu.separer_entrees_cible()
 51      x_train, x_test, y_train, y_test = train_test_split(x, y, test_size=0.2, random_state=42)
    # ... extrait intermediaire omis ...
 80          json.dump({"entrainement": x_train.index.tolist(), "test": x_test.index.tolist()}, fichier, indent=2)
 81      manches = x_test.copy()
 82      manches["total_reel"] = y_test
 83      manches["prediction_modele"] = predictions
 84      with open(os.path.join(dossier, "manches_test.csv"), "w", encoding="utf-8", newline="") as fichier:
 85          manches.to_csv(fichier, index_label="ligne_source")
 86      print(json.dumps(resultats, indent=2, ensure_ascii=False))
 87      print("Modèle et métadonnées sauvegardés dans modeles/.")
```


## Code expliqué - exceptions.py

Niveau A/B : l’exception personnalisée hérite de ValueError. Cela permet de l’intercepter soit comme DonneeInvalideError, soit plus largement comme ValueError. pass laisse le comportement hérité inchangé. Le besoin d’exceptions personnalisées est explicitement demandé par l’énoncé (ch. 8).

```python
class DonneeInvalideError(ValueError):
    """Erreur levée lorsqu'une donnée saisie est invalide."""
    pass
```


## Code expliqué - variables.py

### Variable.__init__ - lignes 11 à 13

Niveau : A - POO. Stocke nom interne et libellé affiché. Les enfants réutilisent ce constructeur via super ; le nom sert de clé, le libellé sert à parler au joueur.

```python
 11      def __init__(self, nom: str, libelle: str):
 12          self._nom = nom
 13          self._libelle = libelle
```

### Variable.valider - lignes 16 à 18

Niveau : B - abstraction, ch. 11 annoncé. Méthode abstraite : définit une obligation pour chaque enfant, sans imposer la même validation. pass ne réalise aucune validation ; la classe abstraite ne doit pas être instanciée directement.

```python
 16      def valider(self, valeur: str):
 17          """Valide une valeur saisie."""
 18          pass
```

### Variable.__str__ - lignes 20 à 21

Niveau : A - POO et formatage. Méthode spéciale __str__ : construit et renvoie une description lisible de l’objet. Elle ne change pas l’état et facilite print(objet).

```python
 20      def __str__(self):
 21          return self._libelle
```

### VariableNumerique.__init__ - lignes 27 à 38

Niveau : A/B - héritage et paramètres. Appelle super pour nom/libellé puis stocke les deux bornes et l’option entier. Les bornes viennent du JSON quand l’interface construit cet objet.

```python
 27      def __init__(
 28          self,
 29          nom: str,
 30          libelle: str,
 31          minimum: float,
 32          maximum: float,
 33          entier: bool = False
 34      ):
 35          super().__init__(nom, libelle)
 36          self._minimum = minimum
 37          self._maximum = maximum
 38          self._entier = entier
```

### VariableNumerique.valider - lignes 40 à 76

Niveau : A - ch. 2 et exceptions. Exige du texte non vide, convertit en float dans un try/except, refuse les nombres non finis et hors intervalle. Si entier=True, vérifie is_integer puis retourne un int ; sinon renvoie un float. DonneeInvalideError fournit un message exploitable par l’interface.

```python
 40      def valider(self, valeur: str) -> float | int:
 41          if not isinstance(valeur, str):
 42              raise DonneeInvalideError(
 43                  "La valeur doit être une chaîne de caractères."
 44              )
 45
 46          if not valeur.strip():
    # ... extrait intermediaire omis ...
 69          if self._entier:
 70              if not nombre.is_integer():
 71                  raise DonneeInvalideError(
 72                      "Veuillez entrer un nombre entier."
 73                  )
 74              return int(nombre)
 75
 76          return nombre
```

### VariableCategorielle.__init__ - lignes 82 à 89

Niveau : A - héritage, tuple. Appelle le parent puis conserve les catégories dans un tuple, collection non modifiable. Cela représente les valeurs admises pour ce champ.

```python
 82      def __init__(
 83          self,
 84          nom: str,
 85          libelle: str,
 86          categories: list[str]
 87      ):
 88          super().__init__(nom, libelle)
 89          self._categories = tuple(categories)
```

### VariableCategorielle.valider - lignes 91 à 107

Niveau : A - chaînes et appartenance. Refuse un type non textuel, une saisie vide et un texte absent du tuple. Renvoie la chaîne reconnue ; l’interface la transmet au modèle.

```python
 91      def valider(self, valeur: str) -> str:
 92          if not isinstance(valeur, str):
 93              raise DonneeInvalideError(
 94                  "Veuillez entrer du texte."
 95              )
 96
 97          if not valeur.strip():
 98              raise DonneeInvalideError(
 99                  "Le champ ne peut pas être vide."
100              )
101
102          if valeur not in self._categories:
103              raise DonneeInvalideError(
104                  f"Catégorie inconnue : {valeur}"
105              )
106
107          return valeur
```


## Code expliqué - jeu.py

### Partie.__init__ - lignes 11 à 15

Niveau : A - POO et listes. Place la cible et tolérance à None, les essais dans une liste vide, et l’état à NON_COMMENCE. La classe contient la logique du jeu, sans dépendre de Tkinter.

```python
 11      def __init__(self):
 12          self._cible = None
 13          self._essais = []
 14          self._etat = "NON_COMMENCE"
 15          self._tolerance = None
```

### Partie.demarrer - lignes 17 à 34

Niveau : A/C - états simples, Decimal documenté. Refuse une prédiction invalide, arrondit la cible au centime et calcule 5 % de tolérance avec minimum 0.01. Vide les anciens essais et place EN_COURS. Une prédiction est reçue : Partie ne connaît pas l’entraînement du modèle.

```python
 17      def demarrer(self, prediction: float):
 18          """Démarre une nouvelle manche avec une cible secrète."""
 19          if not math.isfinite(prediction) or prediction <= 0:
 20              raise DonneeInvalideError("Prédiction invalide.")
 21
 22          self._cible = Decimal(str(prediction)).quantize(
 23              Decimal("0.01"), rounding=ROUND_HALF_UP
 24          )
 25
 26          self._tolerance = max(
 27              Decimal("0.01"),
 28              (self._cible * Decimal("0.05")).quantize(
 29                  Decimal("0.01"), rounding=ROUND_HALF_UP
 30              )
 31          )
 32
 33          self._essais = []
 34          self._etat = "EN_COURS"
```

### Partie.essais_restants - lignes 36 à 38

Niveau : A - ch. 2, 4, 6. Retourne 3 moins la longueur de la liste des propositions valides. Il n’y a pas de compteur supplémentaire à maintenir, ce qui réduit les incohérences.

```python
 36      def essais_restants(self) -> int:
 37          """Retourne le nombre de tentatives restantes."""
 38          return 3 - len(self._essais)
```

### Partie.informations - lignes 40 à 44

Niveau : A - dictionnaire et encapsulation. Après une garde, retourne une copie numérique de la cible et de la tolérance pour l’enregistrement. Ces informations ne doivent pas être envoyées à l’affichage d’une manche active.

```python
 40      def informations(self) -> dict:
 41          """Renvoie cible et tolérance pour la sauvegarde, jamais pour l'affichage actif."""
 42          if self._cible is None:
 43              raise DonneeInvalideError("Aucune partie commencée.")
 44          return {"cible": float(self._cible), "tolerance": float(self._tolerance)}
```

### Partie.proposer - lignes 46 à 90

Niveau : A/C - conditions du cours, Decimal avancé. Refuse toute manche inactive ; analyse le texte en Decimal ; refuse négatif/NaN/infini avant de compter un essai. Arrondit et ajoute une proposition valide. Compare différence et tolérance ; sinon produit l’indice directionnel. Après trois erreurs, marque PERDU. Le résultat contient état, indice et essais restants ; la cible n’apparaît que si la manche est terminée.

```python
 46      def proposer(self, montant: str) -> dict:
 47          """Vérifie une proposition et retourne le résultat."""
 48          if self._etat != "EN_COURS":
 49              raise DonneeInvalideError("Aucune partie active.")
 50
 51          try:
 52              proposition = Decimal(montant.strip())
    # ... extrait intermediaire omis ...
 83              "indice": indice,
 84              "essais_restants": self.essais_restants()
 85          }
 86
 87          if self._etat != "EN_COURS":
 88              resultat["cible"] = float(self._cible)
 89
 90          return resultat
```


## Code expliqué - historique.py

### Historique.__init__ - lignes 11 à 12

Niveau : A/B - POO, Path documenté. Convertit le chemin reçu en objet Path et le garde. Path fournit exists, parent et mkdir ; ces usages correspondent à la même intention que os, bien que la syntaxe diffère du chapitre 5.

```python
 11      def __init__(self, chemin: str):
 12          self._chemin = Path(chemin)
```

### Historique.ajouter - lignes 14 à 27

Niveau : A - ch. 4-5. Relit les lignes ; enumerate donne position et ligne. Si l’identifiant existe, remplace cette ligne et break arrête la recherche. Le else du for est exécuté si aucun break n’a eu lieu : il ajoute alors la nouvelle manche. Enfin sauvegarde la liste entière.

```python
 14      def ajouter(self, enregistrement: dict) -> None:
 15          """Ajoute une partie ou actualise une partie existante."""
 16          donnees = self.lire()
 17
 18          identifiant = enregistrement["id_manche"]
 19
 20          for i, partie in enumerate(donnees):
 21              if partie["id_manche"] == identifiant:
 22                  donnees[i] = enregistrement.copy()
 23                  break
 24          else:
 25              donnees.append(enregistrement.copy())
 26
 27          self._sauvegarder(donnees)
```

### Historique.lire - lignes 29 à 47

Niveau : A/B - CSV et JSON. Si le fichier manque, retourne []. DictReader transforme chaque ligne en dictionnaire. Pour entrees, propositions et indices, json.loads reconstitue les structures imbriquées. Les autres cellules restent des textes : c’est pourquoi le test attend "1" pour essais_utilises.

```python
 29      def lire(self) -> list[dict]:
 30          """Retourne les parties enregistrées."""
 31          if not self._chemin.exists():
 32              return []
 33
 34          with open(
 35              self._chemin, "r", encoding="utf-8", newline=""
    # ... extrait intermediaire omis ...
 40              for ligne in lecteur:
 41                  for champ in ("entrees", "propositions", "indices"):
 42                      if ligne.get(champ):
 43                          ligne[champ] = json.loads(ligne[champ])
 44
 45                  resultat.append(ligne)
 46
 47              return resultat
```

### Historique._sauvegarder - lignes 49 à 80

Niveau : A/B - fichiers structurés. Crée le dossier parent si nécessaire. Ouvre en w : remplace le contenu existant avec toute la liste fournie. DictWriter écrit l’en-tête puis chaque copie de ligne ; json.dumps encode les structures imbriquées en texte. newline="" évite les sauts de ligne CSV indésirables sur Windows.

```python
 49      def _sauvegarder(self, donnees: list[dict]) -> None:
 50          """Enregistre les parties avec un en-tête unique."""
 51          self._chemin.parent.mkdir(
 52              parents=True, exist_ok=True
 53          )
 54
 55          colonnes = [
    # ... extrait intermediaire omis ...
 73
 74                  for champ in ("entrees", "propositions", "indices"):
 75                      ligne[champ] = json.dumps(
 76                          ligne.get(champ, []),
 77                          ensure_ascii=False
 78                      )
 79
 80                  ecrivain.writerow(ligne)
```


## Code expliqué - interface.py

Cette interface remplace la valeur provisoire 120 par ModeleTicket.predire. interface_sauvegarde.py est une ancienne copie, non importée par src.main ; elle peut encore contenir 120 et n’est pas le fichier actif. Ne pas la lancer pour tester le jeu final.

### InterfaceJeu.__init__ - lignes 22 à 245

Niveau : B/C - intégration graphique. Charge le modèle et son JSON puis construit trois onglets. Crée la figure intégrée et le tableau d’historique. Pour chaque variable du JSON, fabrique la bonne classe de validation et le bon widget. Les boutons reçoivent des méthodes comme callbacks, sans parenthèses : l’appel se produira au clic. La longueur de cette méthode vient surtout du placement des widgets.

```python
 22      def __init__(self, fenetre):
 23          self.modele = ModeleTicket()
 24          chemin_json = os.path.join(RACINE, "modeles", "metadonnees.json")
 25          self.modele.charger(os.path.join(RACINE, "modeles", "ticket.joblib"), chemin_json)
 26          with open(chemin_json, encoding="utf-8") as fichier:
 27              self.metadonnees = json.load(fichier)
 28          self.variables = {}
    # ... extrait intermediaire omis ...
238          self.message.pack(pady=20)
239
240          self.bouton_historique = ttk.Button(
241              self.onglet_jeu,
242              text="Voir l'historique",
243              command=self.afficher_historique
244          )
245          self.bouton_historique.pack(pady=15)
```

### InterfaceJeu.commencer - lignes 249 à 310

Niveau : A/C - orchestration. Lit les widgets avec get et strip. Valide par polymorphisme, appelle le vrai modèle, puis demarre la partie avec la prédiction. Crée l’identifiant et l’enregistrement, sauvegarde, verrouille les caractéristiques et active Proposer. Les erreurs de validation affichent un message puis return ; elles ne doivent pas démarrer une manche.

```python
249      def commencer(self):
250          #  Récupérer les sept valeurs saisies
251          entrees = {}
252
253          for nom, champ in self.champs.items():
254              valeur = champ.get().strip()
255
    # ... extrait intermediaire omis ...
303              champ.config(state="disabled")
304          self.bouton_commencer.config(state="disabled")
305          self.champ_prix.delete(0, tk.END)
306          self.bouton_proposer.config(state="normal")
307
308          self.message.config(
309              text="Partie commencée ! Tu as 3 essais."
310          )
```

### InterfaceJeu.changement_onglet - lignes 314 à 317

Niveau : B - événement Tkinter. Le paramètre evenement est fourni par Tkinter. Compare l’onglet actif à l’identifiant de celui d’historique et déclenche sa lecture si nécessaire.

```python
314      def changement_onglet(self, evenement):
315          """Actualise les données quand on ouvre l'onglet Historique."""
316          if self.onglets.select() == str(self.onglet_historique):
317              self.actualiser_historique()
```

### InterfaceJeu.proposer - lignes 321 à 378

Niveau : A/B - contrôleur. Lit la proposition, délègue à Partie.proposer et intercepte l’exception de saisie. Ajoute ensuite proposition/indice à l’enregistrement, actualise l’historique et le graphique, affiche les essais restants. Si la partie est finie, révèle la cible et déverrouille les caractéristiques pour la suivante.

```python
321      def proposer(self):
322          montant = self.champ_prix.get()
323
324          try:
325              # 1. Vérifier la proposition avec le jeu
326              resultat = self.partie.proposer(montant)
327
    # ... extrait intermediaire omis ...
371              self.bouton_proposer.config(state="disabled")
372              self.bouton_commencer.config(state="normal")
373              for nom, champ in self.champs.items():
374                  etat = "readonly" if isinstance(self.variables[nom], VariableCategorielle) else "normal"
375                  champ.config(state=etat)
376
377          self.message.config(text=texte)
378          self.champ_prix.delete(0, tk.END)
```

### InterfaceJeu.afficher_historique - lignes 382 à 385

Niveau : B - widgets. Actualise les lignes avant de sélectionner l’onglet. Cela n’ouvre pas une nouvelle fenêtre et n’efface pas les données enregistrées.

```python
382      def afficher_historique(self):
383          """Affiche l'onglet Historique et actualise les données."""
384          self.actualiser_historique()
385          self.onglets.select(self.onglet_historique)
```

### InterfaceJeu.actualiser_historique - lignes 388 à 423

Niveau : A/B - boucle et Treeview. Efface d’abord les lignes du tableau visuel, puis relit le fichier. Affiche Secret pour EN_COURS, sinon la cible. insert ajoute chaque rangée au widget ; cela ne modifie pas le fichier historique.

```python
388      def actualiser_historique(self):
389          """Actualise le tableau des parties enregistrées."""
390
391          # Effacer les anciennes lignes
392          for ligne in self.tableau_historique.get_children():
393              self.tableau_historique.delete(ligne)
394
    # ... extrait intermediaire omis ...
416                  values=(
417                      partie["horodatage"],
418                      partie["mode"],
419                      partie["essais_utilises"],
420                      partie["etat"],
421                      cible
422                  )
423              )
```

### InterfaceJeu.mettre_a_jour_simulation - lignes 425 à 458

Niveau : A/C - Matplotlib puis Tkinter. clear efface les courbes précédentes. range construit les numéros des essais et plot trace leurs valeurs. axhline ajoute le prix secret seulement quand une cible est transmise à la fin. Les titres, axes et légende rendent le graphique lisible ; canvas.draw met l’image à jour dans Tkinter.

```python
425      def mettre_a_jour_simulation(self, propositions, cible=None):
426          """Actualise le graphique à partir des propositions."""
427
428          graphique = self.graphique_simulation
429          graphique.clear()
430
431          essais = list(range(1, len(propositions) + 1))
    # ... extrait intermediaire omis ...
451          graphique.set_ylabel("Prix ($)")
452          graphique.set_xticks(essais)
453          graphique.grid(True)
454
455          if propositions or cible is not None:
456              graphique.legend()
457
458          self.canvas_simulation.draw()
```

Paramètres graphiques : pack place les widgets ; fill/expand gèrent l’espace, padx/pady les marges. Combobox readonly limite le choix. config(state="disabled") verrouille ; normal réactive les champs libres ; readonly réactive les listes. Treeview fournit les lignes d’historique. FigureCanvasTkAgg sert de pont entre une Figure Matplotlib et un widget Tkinter : c’est la principale intégration graphique avancée.


## Code expliqué - main.py

### main - lignes 7 à 16

Niveau : A/B - modules et boucle graphique. Crée Tk, tente de construire InterfaceJeu, affiche une erreur si le chargement échoue puis détruit la fenêtre. Sinon mainloop attend les événements. La garde __name__ évite un lancement lors d’un import.

```python
  7  def main():
  8      """Lance le jeu Devine le prix en trois essais."""
  9      fenetre = tk.Tk()
 10      try:
 11          application = InterfaceJeu(fenetre)
 12      except (OSError, ValueError) as erreur:
 13          messagebox.showerror("Démarrage impossible", f"Impossible de charger le modèle : {erreur}")
 14          fenetre.destroy()
 15          return
 16      fenetre.mainloop()
```


## 14. Les tests, expliqués par fichier

Vérification effectuée le 18 novembre 2026 : 32 cas pytest réussissent dans l’environnement de vérification. Un cas paramétré est compté plusieurs fois : le nombre de tests exécutés est donc supérieur au nombre de fonctions test_*. La couverture n’a pas été mesurée pour ce document.

| Fichier | Ce qu’il vérifie |
|---|---|
| test_donnees.py | Date américaine 1/5 = 5 janvier ; heure ; X à sept colonnes ; cible ; fichier/colonne absents ; prix invalide ; ordre d’appel ; copie sans modification de l’état. |
| test_modele.py | RMSE connue et comparaison sklearn ; tailles/NaN invalides ; relation artificielle simple ; sauvegarde/rechargement ; saisies et catégories ; absence de modèle ; indices train/test disjoints. |
| test_jeu.py | Tolérance, trois essais, quatrième refusé et saisie invalide qui ne perd pas une chance. |
| test_variables.py | Valeur numérique normale ; vide, texte, négatif, hors bornes, NaN/infini ; catégorie valide et inconnue. |
| test_historique.py | Écriture/relecture des listes JSON dans CSV et remplacement d’une même manche sans doublon. |

assert exprime une attente ; pytest.approx compare des flottants avec tolérance ; pytest.raises exige une exception ; parametrize répète les cas ; fixture fournit des données de départ ; tmp_path isole les fichiers temporaires. Les mécanismes exacts de pytest sont à vérifier avec la documentation, car le chapitre 8 original n’est pas disponible ici.

Limite d’un test existant : test_quatrieme_proposition_refusee intercepte Exception, ce qui est trop large pour prouver le type d’erreur. De plus, sa dernière assertion ne garantit pas à elle seule qu’un quatrième essai soit toujours refusé. Une amélioration serait pytest.raises(DonneeInvalideError). Les tests passent, mais cela ne prouve pas l’absence de tout défaut ni la qualité visuelle de la fenêtre.

test_donnees.py : transaction, charger_exemple, test_date_americaine_et_contrat, test_fichier_absent, test_colonne_absente, test_prix_invalide, test_ordre_appels, test_resultats_ne_modifient_pas_etat.

test_historique.py : test_ajouter_et_lire_historique, test_mise_a_jour_sans_doublon.

test_jeu.py : test_tolerance_prix, test_trois_essais_maximum, test_quatrieme_proposition_refusee, test_saisie_invalide_sans_perdre_essai.

test_modele.py : test_rmse_connue_et_sklearn, test_rmse_invalide, test_sauvegarde_et_validation, test_modele_non_charge, test_separation_sauvegardee.

test_variables.py : test_variable_numerique, test_variable_numerique_invalide, test_categorie_valide, test_categorie_invalide.


## 15. Ce qu’il reste à connaître ou à améliorer

Le document décrit l’état existant sans modifier les règles ou le code du jeu. Les points suivants sont des limites constatées, pas des fonctionnalités déjà présentes.

Les règles 3 essais et 5 % sont écrites dans jeu.py. Les valeurs similaires du JSON sont descriptives ; il faut modifier la logique et les tests si vous changez la difficulté.

La liste des catégories est validée, mais une combinaison de catégories pourtant autorisées n’a pas forcément été vue. Les bornes de prix et d’heure ne constituent pas une preuve de fiabilité.

Le symbole $ de l’interface n’est pas confirmé par le CSV. Une version rigoureuse afficherait unités monétaires tant que la devise source n’est pas établie.

L’onglet Simulation n’a pas de deuxième mode de saisie. Le jeu ne tire pas automatiquement une ligne de manches_test.csv ; c’était une piste du guide, pas la réalisation actuelle.

Les méthodes d’interface ne comportent pas toutes des annotations et docstrings complètes. Des imports et variables provisoires restent inutilisés ; un bouton Commencer est construit une première fois sans être affiché. Ils n’expliquent pas une prédiction constante et pourraient être nettoyés.

Les saisies ordinaires invalides sont gérées ; un nombre Decimal d’une longueur extrême peut encore lever une exception d’arrondi non interceptée. La sauvegarde CSV réécrit tout le fichier et n’est pas conçue pour plusieurs applications écrivant simultanément.

Les quatre champs structurels du modèle et du JSON doivent rester compatibles. Charger un joblib provenant d’une source inconnue peut exécuter du code ; conserver les fichiers du projet et les versions sauvegardées.

La licence et la provenance exacte restent à confirmer. Les résultats sauvegardés n’ont pas été recalculés par un nouvel entraînement pendant cette rédaction ; ils ont été lus dans les métadonnées et le chargement/prédiction a été vérifié.

La couverture, les validations réelles A/B/C/D, la CI verte, l’installation propre et les documents de remise ne sont pas prouvés par ce PDF. Ne pas les déclarer terminés sans vérification.


## 16. Préparer l’oral : questions et réponses

### Que prédit-on exactement ?

Le total d’une transaction ; le joueur doit retrouver l’estimation arrondie, pas son prix unitaire.

### Pourquoi ne pas utiliser Quantity ?

Prix × quantité × 1.05 redonne exactement Total dans ce fichier : ce serait une règle comptable plutôt qu’une estimation avec quantité inconnue.

### Pourquoi X est-il un tableau ?

scikit-learn attend une ligne par observation et une colonne par caractéristique. Même une seule situation doit être un DataFrame à une ligne.

### Pourquoi encoder les catégories ?

La régression attend des nombres. OneHotEncoder représente les choix par indicateurs, sans donner un ordre numérique arbitraire aux catégories.

### Quelle différence entre fit et predict ?

fit apprend les coefficients et le prétraitement ; predict utilise ce qui a déjà été appris. Le jeu ne fait que predict.

### Pourquoi 42 ?

C’est une graine arbitraire fixe pour reproduire le partage ; elle ne rend pas le modèle meilleur.

### Que prouve RMSE 188.35 ?

L’erreur quadratique moyenne racine sur le test. Plus bas que la référence 255.75, mais encore importante ; aucun taux de précision garanti.

### Pourquoi Decimal ?

Pour arrondir et comparer les montants au centime selon une règle explicite.

### Pourquoi le même prix revient-il ?

Même modèle et mêmes entrées donnent la même prédiction. L’ancien 120 constant venait d’une valeur de test codée en dur, désormais remplacée.

### Qui a écrit le code ?

Présenter les contributions humaines et l’assistance IA réelles, appuyées par Git et le journal ; ne pas attribuer une origine déduite seulement du style.


## 17. Sources et périmètre de vérification

Sources primaires locales : fichiers actifs src/main.py, interface.py, donnees.py, exploration.py, modele.py, entrainer.py, jeu.py, variables.py, exceptions.py et historique.py ; cinq fichiers tests/test_*.py ; modeles/metadonnees.json et separation.json ; CSV local ; énoncé du Projet 2. Les fonctions du fichier interface_sauvegarde.py ne sont pas actives dans le lancement normal.

Supports de cours : chapitre_2.pdf ; Chapitre_03_Exercices.pdf ; chapitre_4.pdf ; chapitre_5.pdf ; chapitre_6.pdf ; chapitre_7.pdf ; chapitre_12.pdf ; chapitre_13.pdf ; Exercices_preparation_TP4.pdf. Compléments personnels : POO exos.py, revision Cp01.py et TP5_src/TP5_src/exercice_2_telemetrie_csv/enonce.md, exercice_3_inventaire_json/enonce.md, exercice_4_archivage_os/enonce.md. Chapitres originaux 1 et 8-11 absents.

Documentation officielle consultée pour les intégrations spécifiques :

https://scikit-learn.org/stable/modules/compose.html

https://scikit-learn.org/stable/model_persistence.html

https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.OneHotEncoder.html

https://matplotlib.org/stable/gallery/user_interfaces/embedding_in_tk_sgskip.html

https://docs.python.org/3/library/decimal.html

https://docs.python.org/3/library/tkinter.html

Provenance externe candidate, non confirmée par accès à la page durant cette analyse : https://www.kaggle.com/datasets/aungpyaeap/supermarket-sales . Vérifier licence et description sur votre source de téléchargement.

Vérifications réalisées : lecture du code actif et des supports disponibles ; lecture des domaines et résultats JSON ; recomptage des catégories du CSV ; 32 tests réussis ; prédiction de l’exemple à 292.0296988810851. Aucune nouvelle revendication de contribution humaine, d’accord de l’auxiliaire ou de licence n’a été inventée.
