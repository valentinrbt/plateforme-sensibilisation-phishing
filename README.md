# Phishing Prevention Platform - Projet Master 1 Informatique

## Objectif
Cette plateforme est un outil complet dédié à la lutte contre le phishing. Elle combine un volet pédagogique (apprentissage et quiz) et un outil technique d'analyse d'emails pour aider les utilisateurs à détecter les tentatives de fraude.

## Aperçu de la Plateforme

Voici un aperçu de la page d'accueil de notre plateforme interactive :

![Accueil de la Plateforme Phishing Awareness](static/img/accueil.png)

## Fonctionnalités Clés

### 🛡️ Analyseur d'Emails
L'outil d'analyse (`analyzer.py`) examine les fichiers `.eml` pour identifier les indicateurs de compromission :
* **Analyse de réputation de domaine** : Comparaison avec une liste blanche de domaines de confiance.
* **Détection de Typosquattage** : Calcul de la distance de Levenshtein pour repérer les domaines visuellement proches (ex: `g00gle.com` au lieu de `google.com`).
* **Vérification DNS & Sécurité** : Analyse des enregistrements SPF, DKIM et DMARC dans les headers pour vérifier l'authenticité de l'expéditeur.
* **Inspection d'URLs** : Détection des liens suspects et des redirections masquées.

### 🎓 Modules Pédagogiques
* **Niveaux Progressifs** : Contenu adapté pour les débutants et les utilisateurs avancés.
* **Quiz Interactif** : Évaluation des connaissances avec un système de score dynamique en JavaScript.

## Stack Technique
* **Backend** : Python 3 / Flask
* **Analyse de données** : Heuristiques personnalisées pour le parsing de fichiers mail
* **Frontend** : HTML5 / CSS3 / JavaScript

## Installation et Lancement

```bash
# 1. Cloner le projet
git clone https://github.com/valentinrbt/plateforme-sensibilisation-phishing
cd phishing_site

# 2. Créer l'environnement virtuel
python3 -m venv .env
source .env/bin/activate

# 3. Installer les dépendances
pip install -r requirements.txt

# 4. Lancer l'application
python app.py
```

L'application sera disponible sur http://127.0.0.1:5000.