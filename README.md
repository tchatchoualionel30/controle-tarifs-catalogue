# Tarifs · Contrôle avant import fournisseur

Sur **121 lignes**, 99 sont admises, 12 exigent une décision et 10 sont bloquées. Le premier import comporte 42 mises à jour et 15 créations. Les 42 lignes inchangées restent hors du fichier.

<!-- guide-start -->
[Guide de démonstration de deux pages](docs/guide.pdf) · [Vue détaillée en HD](docs/detail.png) · [Résultats des 5 tests](docs/verification.md)

[![Contrôle des tarifs fournisseurs](docs/synthese.png)](docs/synthese.png)
<!-- guide-end -->

## Démo guidée

Ouvrir [index.html](index.html) dans un navigateur après téléchargement ou clonage du dépôt. Le tableau est autonome et utilisable hors ligne.

1. Cliquer sur **Comparer les colis**. ART-0001 passe de 18 € les 12 unités à 24 € les 24. Le prix unitaire diminue de 1,50 € à 1,00 €, soit −33,3 %. Ce dépassement du seuil demande un accord.
2. Choisir la ligne 3. Le colisage nul empêche le calcul du prix. La ligne ne peut pas être validée manuellement.
3. Revenir à la ligne 2 et accepter. Sur tout le lot, la file **Validation et export** passe de 57 à 58 changements.
4. Télécharger le CSV. Le journal de session retire les clés déjà exportées. Le bouton redevient actif si une nouvelle décision ajoute une ligne.

## Rejouer les calculs

Depuis la racine du dépôt, avec Python 3.11 ou supérieur et une connexion lors de la première installation.

~~~sh
python -m pip install -r requirements.txt
python run.py
~~~

La commande régénère les données de démonstration dans [data](data/), reconstruit les [exports](exports/) et la page, puis exécute les tests. Garder les fichiers de travail personnels à part. Pour tester de nouveau les résultats déjà produits, utiliser `python -m unittest -v`.

- [Dictionnaire, hypothèses et règles](docs/methode.md)
- [Compte rendu des tests](docs/tests.txt)

Les données et les acteurs sont fictifs. Ce cas pédagogique indépendant ne décrit aucune activité réelle. Aucune connexion métier ni transmission de données.
