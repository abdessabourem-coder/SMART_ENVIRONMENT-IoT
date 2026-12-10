# SMART_ENVIRONMENT

### Système intelligent de surveillance et de régulation de l'environnement intérieur

---

## 1. Présentation du projet

SMART_ENVIRONMENT est un système IoT de surveillance et de régulation de l'environnement intérieur.

Il permet de surveiller plusieurs salles à l'aide de capteurs simulés, de collecter les mesures environnementales et de détecter automatiquement les situations anormales.

Le système utilise une architecture distribuée basée sur MQTT, Docker et FastAPI.

L'objectif est d'assurer le suivi des conditions environnementales et de déclencher automatiquement des actions de régulation lorsque cela est nécessaire.

## 2. Architecture du système

Le système est organisé en quatre couches principales :

1. **Couche objets :** simulation des capteurs de température, d'humidité et de CO₂, ainsi que des actionneurs.
2. **Couche Edge :** Gateway responsable de la validation des messages, de la classification des conditions et de l'application des règles automatiques.
3. **Couche plateforme :** Broker MQTT Mosquitto, MQTT Handler, Backend FastAPI et base de données SQLite.
4. **Couche application :** tableau de bord Web permettant de visualiser les mesures, les alertes et l'état des actionneurs.

Le protocole MQTT assure la communication entre les différents composants du système.

Le diagramme détaillé est disponible dans `docs/architecture_diagram.md`.

## 3. Technologies utilisées

- **Python 3.13 :** logique métier, simulation et traitement des données.
- **FastAPI :** développement de l'API Backend.
- **MQTT / Mosquitto :** communication entre les composants IoT.
- **SQLite :** stockage persistant des données.
- **Docker et Docker Compose :** conteneurisation et orchestration des services.
- **HTML, CSS et JavaScript :** développement du tableau de bord Web.
- **JWT :** gestion de l'authentification.

## 4. Salles simulées

Le système simule trois salles :

| Salle | Identifiant | Description |
|---|---|---|
| Salle A | room_A | Salle de travail |
| Salle B | room_B | Salle de réunion |
| Salle C | room_C | Salle de laboratoire |

Chaque salle dispose de capteurs simulés mesurant :

- Température (°C).
- Humidité (%).
- Concentration de CO₂ (ppm).

Chaque salle possède également un actionneur de ventilation simulé.

## 5. Fonctionnalités principales

- Collecte périodique des mesures environnementales.
- Transmission des données au format JSON via MQTT.
- Surveillance de plusieurs salles.
- Classification des conditions en trois états :
  - NORMAL
  - ATTENTION
  - CRITICAL
- Détection des dépassements de seuils.
- Génération et stockage des alertes.
- Régulation automatique de la ventilation selon les règles définies.
- Visualisation des mesures et de leur historique.
- Affichage de l'état des actionneurs.
- Authentification pour accéder au tableau de bord.

## 6. Structure du projet

```text
SMART_ENVIRONMENT/
│
├── backend/
│   ├── main.py
│   ├── auth.py
│   └── ...
│
├── dashboard/
│   ├── css/
│   ├── js/
│   └── ...
│
├── database/
│
├── docs/
│   ├── architecture.md
│   ├── architecture_diagram.md
│   └── screenshots/
│
├── gateway/
│
├── mosquitto/
│   └── mosquitto.conf
│
├── simulator/
│
├── tests/
│   └── test_rules.py
│
├── .dockerignore
├── .env.example
├── .gitignore
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md
```

Les fichiers `.env`, `.env.docker` et `mosquitto/passwordfile` doivent être créés localement et ne sont pas inclus dans l'archive pour des raisons de sécurité.

## 7. Installation et lancement

### Prérequis

- Docker Desktop avec Docker Compose.
- Python 3.13 ou une version compatible pour exécuter les tests et préparer les identifiants.
- Git (facultatif si le projet est téléchargé sous forme ZIP).

### Préparation de l'environnement Python

Créer un environnement virtuel et installer les dépendances :

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### Étape 1 : Récupérer le projet

Extraire l'archive ZIP du projet, puis ouvrir PowerShell dans le dossier `SMART_ENVIRONMENT`.

### Étape 2 : Préparer les fichiers d'environnement

Créer les fichiers `.env` et `.env.docker` à partir du modèle `.env.example` :

```powershell
Copy-Item .env.example .env
Copy-Item .env.example .env.docker
```

Modifier `.env.docker` et définir des valeurs personnelles pour :

- `MQTT_USERNAME` : nom d'utilisateur MQTT.
- `MQTT_PASSWORD` : mot de passe MQTT.
- `JWT_SECRET_KEY` : clé secrète JWT aléatoire.
- `ADMIN_USERNAME` : nom d'utilisateur administrateur.
- `ADMIN_PASSWORD_HASH` : hash Argon2 du mot de passe administrateur.

Pour générer une clé JWT aléatoire :

```powershell
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

Copier le résultat dans `JWT_SECRET_KEY` du fichier `.env.docker`.

Pour générer le hash Argon2 avec Python :

```powershell
@'
from getpass import getpass
from pwdlib import PasswordHash

password = getpass("Mot de passe administrateur: ")
confirmation = getpass("Confirmer le mot de passe: ")

if password != confirmation:
    raise SystemExit("Les mots de passe ne correspondent pas.")

print(PasswordHash.recommended().hash(password))
'@ | .\.venv\Scripts\python.exe -
```

Copier le hash obtenu dans `ADMIN_PASSWORD_HASH` du fichier `.env.docker`.

Les identifiants MQTT configurés dans `.env.docker` doivent correspondre à ceux utilisés pour créer le fichier de mots de passe Mosquitto.

### Étape 3 : Créer le fichier de mots de passe Mosquitto

Le fichier `mosquitto/passwordfile` n'est pas fourni dans l'archive pour des raisons de sécurité.

Le script PowerShell suivant récupère automatiquement le nom d'utilisateur MQTT depuis `.env.docker` et crée le fichier uniquement s'il n'existe pas déjà :

```powershell
$env:MQTT_USER = (Get-Content .env.docker | Where-Object { $_ -match "^MQTT_USERNAME=" } | Select-Object -First 1).Split("=",2)[1]

if ([string]::IsNullOrWhiteSpace($env:MQTT_USER)) {
    throw "MQTT_USERNAME est manquant dans .env.docker."
}

if (Test-Path "mosquitto/passwordfile") {
    Write-Host "passwordfile existe déjà - aucune modification."
} else {
    docker run --rm -it -v "${PWD}/mosquitto:/mosquitto/config" eclipse-mosquitto:2 mosquitto_passwd -c /mosquitto/config/passwordfile $env:MQTT_USER

    if ($LASTEXITCODE -ne 0) {
        throw "La création du fichier passwordfile a échoué."
    }
}

Remove-Item Env:MQTT_USER
```

Saisir le même mot de passe que celui défini dans `MQTT_PASSWORD` de `.env.docker`.

Si Mosquitto rencontre un problème de permission lors de l'ouverture du fichier, exécuter :

```powershell
docker run --rm -v "${PWD}/mosquitto:/mosquitto/config" --entrypoint sh eclipse-mosquitto:2 -c "chmod 644 /mosquitto/config/passwordfile"
```

### Étape 4 : Construire et démarrer les services

```powershell
docker compose up -d --build
```

### Étape 5 : Vérifier les services

```powershell
docker compose ps
```

Les six services attendus sont :

- mosquitto
- backend
- mqtt_handler
- gateway
- sensors
- actuators

### Étape 6 : Accéder au tableau de bord

Ouvrir dans le navigateur :

```text
http://localhost:8000/login-page
```

Se connecter avec les identifiants administrateur configurés précédemment.

### Arrêter les services

```powershell
docker compose down
```

Les volumes nommés permettent de conserver les données après l'arrêt des conteneurs. Ne pas utiliser `docker compose down -v` si l'on souhaite conserver ces données.

## 8. Tests et validation

### Tests unitaires

Après avoir préparé l'environnement Python :

```powershell
.\.venv\Scripts\python.exe -m pytest tests/test_rules.py -v
```

### Vérification de la configuration Docker

```powershell
docker compose config --quiet
```

### Vérification de la gestion des erreurs MQTT

Un message contenant un JSON invalide est envoyé sur le topic :

```text
smartenv/rooms/room_A/sensors/telemetry
```

Le Gateway rejette le message et affiche une erreur dans ses logs :

```text
Erreur : message JSON invalide.
```

Le traitement des autres salles continue normalement, sans arrêt du service.

Pour consulter les logs :

```powershell
docker compose logs --tail 30 gateway
```

### Scénario de démonstration

Le scénario de démonstration vérifie :

1. La réception des mesures des capteurs.
2. La classification de l'état environnemental.
3. Le déclenchement d'une commande automatique de ventilation.
4. La réception de la confirmation de l'actionneur.
5. Le retour à l'état NORMAL.
6. L'enregistrement des mesures, alertes et commandes dans SQLite.

## 9. Sécurité

Le projet intègre plusieurs mesures de sécurité :

- Authentification obligatoire pour accéder au tableau de bord et aux API protégées.
- Broker MQTT avec authentification et accès anonyme désactivé.
- Secrets stockés dans des fichiers d'environnement exclus du dépôt Git.
- Cookies de session HttpOnly avec SameSite Strict.
- Validation des messages MQTT reçus.
- Persistance des données dans des volumes Docker.

Pour un déploiement en HTTPS, le paramètre `COOKIE_SECURE` doit être activé (`true`). En environnement local HTTP, il reste à `false`.

## 10. Améliorations futures

Plusieurs améliorations peuvent être envisagées :

- Ajout de capteurs physiques réels.
- Déploiement sur une plateforme Cloud.
- Ajout de statistiques et de rapports avancés.
- Configuration des seuils depuis le tableau de bord.
- Ajout d'un mode manuel pour les actionneurs.
- Intégration de notifications en temps réel.
