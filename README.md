# Projet NetOps Atlas – Fatima Ezzahra Arfaoui (E55)

Outil Python qui inventorie, supervise et configure le réseau d'Atlas Distribution
avec les API de Catalyst Center, d'un routeur IOS XE et de l'APIC (ACI).

## Installation (Mac)

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    cp .env.exemple .env

## Fichier .env

Renseigner `ETUDIANT`, puis les adresses et identifiants des trois sandboxes
(`DNAC_*`, `XE_*`, `APIC_*`). Ce fichier ne doit jamais être publié dans Git.

## Commandes

    python atlas.py -h
    python atlas.py inventaire
    python atlas.py sante
    python atlas.py deployer
    python atlas.py etat
    python atlas.py nettoyer

`deployer` et `nettoyer` peuvent être relancées sans erreur ni doublon.

## Mode plan B

Mettre `PLAN_B=1` dans `.env` : les réponses du dossier `planb` sont utilisées et
les écritures sont simulées.

## Preuves

`captures/rapport_seuil100.md` : la sandbox avait un score de 100, qui n'est pas
inférieur au seuil. Ce rapport a donc été produit avec les données du plan B
(score 75) pour montrer l'alerte.
