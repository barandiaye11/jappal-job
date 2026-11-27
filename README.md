# PLATEFORME DE GESTION DES STAGES

## 1. Présentation du projet

La Plateforme de Gestion des Stages est une application web développée avec Python et Django. Elle facilite la mise en relation entre les étudiants à la recherche de stages et les entreprises qui proposent des offres.

## 2. Fonctionnalités principales

### Espace étudiant
- Inscription et connexion.
- Consultation et recherche des offres de stage.
- Dépôt du CV.
- Candidature aux offres.
- Suivi des candidatures.
- Consultation des notifications.

### Espace entreprise
- Inscription et connexion.
- Gestion du profil entreprise.
- Publication des offres de stage.
- Modification et suppression des offres.
- Consultation des candidatures.
- Consultation des profils et CV des étudiants.
- Acceptation ou refus des candidatures.

### Administration
- Gestion des utilisateurs et des données depuis l'administration Django.

## 3. Technologies utilisées

- Python
- Django
- SQLite
- HTML
- CSS
- JavaScript
- Visual Studio Code

## 4. Installation du projet

### Prérequis
- Python installé.
- pip installé.

### Étape 1 : Ouvrir le dossier du projet

Ouvrir le dossier `plateforme_stages` dans Visual Studio Code.

### Étape 2 : Créer un environnement virtuel

```bash
python -m venv venv
```

### Étape 3 : Activer l'environnement virtuel

Sous Windows :

```bash
venv\Scripts\activate
```

### Étape 4 : Installer les dépendances

```bash
pip install -r requirements.txt
```

### Étape 5 : Appliquer les migrations

```bash
python manage.py migrate
```

### Étape 6 : Lancer le serveur

```bash
python manage.py runserver
```

### Étape 7 : Accéder à l'application

Ouvrir le navigateur et saisir :

http://127.0.0.1:8000/

## 5. Base de données

Le projet utilise SQLite. Le fichier de base de données est `db.sqlite3`.

## 6. Auteur

Projet réalisé dans le cadre du module de Programmation Orientée Objet en Python et Django.

Année académique : 2025-2026.