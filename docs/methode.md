# Tarifs · Contrôle avant import fournisseur

## Entrées

- `tarif_fournisseur.xlsx` contient une ligne par période de tarif pour un couple fournisseur et SKU. Les neuf champs obligatoires sont fournisseur, sku, ean, colisage en unités, prix_colis, devise, date_effet, date_fin et unite.
- `catalogue_erp.csv` est une photographie du catalogue avant le lot, sans historique tarifaire. prix est le prix du colis. `correspondances.csv` rattache la paire fournisseur et SKU à l’identifiant article. Une clé nouvelle reçoit un identifiant déterministe.
- `regles.csv` fixe la devise EUR, l’unité U et le seuil d’arbitrage à 20 % de variation absolue. La complétude est le nombre de champs non vides divisé par neuf fois le nombre de lignes. La validité est contrôlée séparément.

## Règles d’intégration

Les codes sont de type texte. Les montants utilisent Decimal, virgule française acceptée. Le prix unitaire est arrondi à quatre décimales. Les variations utilisent ce prix normalisé. Le contrôle EAN vérifie la longueur, les chiffres et la clé modulo 10. Les identifiants sont fictifs. Un EAN sur deux articles différents bloque les deux lignes. Une période inclut ses bornes. Deux intervalles qui se recouvrent pour une même clé sont exclus. Le contrôle de chevauchement porte sur le lot reçu, seul historique disponible.

Une unité ou devise incompatible, un prix ou colisage invalide, une incohérence d’identifiant ou une période incorrecte nécessitent une correction à la source. Seuls les dépassements de seuil sur des lignes autrement conformes sont arbitrables. Un article nouveau sans référence de prix est classé en création.

## Sorties et rejeu

`controle.csv` conserve le numéro physique du classeur, les anciens et nouveaux prix, le motif et la décision. `a_revoir.csv` regroupe blocages et demandes de validation. Les fichiers creations.csv et modifications.csv contiennent uniquement les changements admis d’office. Le CSV interactif précise l’opération et inclut les décisions locales.

Le journal simulé mémorise une empreinte de la clé, du tarif, du conditionnement et de la période. Le second passage charge ce journal et produit `rejeu.csv` vide, hors en-tête. Le navigateur conserve son propre journal en mémoire jusqu’au rechargement. La reconstruction complète repart volontairement du lot initial. En situation réelle, persister le journal après accusé d’intégration par le système cible et sécuriser les décisions. Aucune écriture ERP. Le format d’import reste générique.

## Reproductibilité

Le générateur emploie la graine 42. Les dates sont fixes et les fichiers CSV sont encodés en UTF-8 avec BOM, séparateur point-virgule. Importer les codes et identifiants en texte. Les montants, volumes et priorités de départ sont simulés. Les résultats du tableau sont calculés localement. Toute modification interactive est temporaire, sauf téléchargement explicite. Le modèle a été conçu pour les fichiers fournis et nécessite une validation de schéma et des droits d’accès avant toute adaptation à des données externes.
