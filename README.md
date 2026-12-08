# SMART_ENVIRONMENT
### Système intelligent de surveillance et de régulation de l'environnement intérieur

**Projet académique – S5 | Année universitaire 2026–2027**

## 1. Présentation du projet

SMART_ENVIRONMENT est une solution IoT permettant de surveiller et de réguler automatiquement les conditions environnementales de plusieurs espaces intérieurs.

Le système simule trois salles et collecte les données suivantes :
- Température (°C)
- Humidité (%)
- Concentration de CO₂ (ppm)

Chaque salle dispose d'un système de ventilation simulé qui peut être commandé automatiquement selon les conditions mesurées.

## 2. Architecture

Le projet est organisé en quatre couches :

1. **Objets IoT :** simulation des capteurs et des actionneurs.
2. **Passerelle Edge :** réception, validation et traitement local des mesures.
3. **Plateforme IoT :** communication MQTT, API FastAPI et stockage SQLite.
4. **Application :** tableau de bord Web pour visualiser les mesures, alertes et états des actionneurs.

## 3. Technologies utilisées

| Composant         | Technologie                 |
|-------------------|-----------------------------|
| Langage principal | Python                      |
| Communication IoT | MQTT                        |
| Broker MQTT       | Eclipse Mosquitto           |
| API Backend       | FastAPI                     |
| Base de données   | SQLite                      |
| Interface Web     | HTML, CSS, JavaScript       |
| Graphiques        | Chart.js                    |
| Conteneurisation  | Docker et Docker Compose    |
| Authentification  | JWT et cookies HttpOnly     |
|-------------------------------------------------|
## 4. Salles simulées

| Identifiant | Nom     | Type         | Capacité |
|-------------|---------|--------------|----------|
| room_A      | Salle A | Classroom    | 40       |
| room_B      | Salle B | Office       | 15       |
| room_C      | Salle C | Computer Lab | 25       |
|-------------------------------------------------|

Chaque salle possède trois mesures environnementales et un actionneur de ventilation simulé.

## 5. Fonctionnalités principales

- Surveillance en temps réel des trois salles.
- Collecte périodique des données des capteurs.
- Classification des conditions : NORMAL, ATTENTION et CRITICAL.
- Détection des dépassements de seuils.
- Génération et enregistrement des alertes.
- Régulation automatique de la ventilation selon le niveau de CO₂.
- Transmission bidirectionnelle des données et des commandes via MQTT.
- Historique des mesures et des événements.
- Tableau de bord Web protégé par authentification.
- Persistance des données avec Docker Volumes.

## 6. Structure du projet


SMART_ENVIRONMENT/
├── backend/
├── dashboard/
├── database/
├── docs/
├── gateway/
├── mosquitto/
├── simulator/
├── tests/
├── .env.example
├── docker-compose.yml
├── Dockerfile
├── requirements.txt
└── README.md


## 7. Installation et lancement

### Prérequis

- Python 3.13 ou version compatible.
- Docker Desktop.
- Docker Compose.
- Git.

### Étape 1 : Cloner le projet

```bash
git clone <URL_DU_DEPOT>
cd SMART_ENVIRONMENT
```

### Étape 2 : Configurer les variables d'environnement

Créer les fichiers `.env` et `.env.docker` à partir du modèle `.env.example`, puis renseigner les paramètres nécessaires.

**Important :** utiliser des mots de passe et des clés secrètes personnels. Ne jamais publier les fichiers contenant des secrets.

### Étape 3 : Lancer l'application

```bash
docker compose up -d --build
```

### Étape 4 : Vérifier les services

```bash
docker compose ps
```

### Étape 5 : Consulter le tableau de bord

Ouvrir dans le navigateur :

```text
http://localhost:8000/login-page
```

L'accès nécessite les identifiants administrateur configurés dans les variables d'environnement.

### Arrêter les services

```bash
docker compose down
```

Les volumes nommés permettent de conserver les données même après l'arrêt des conteneurs.

## 8. Tests

Exécuter les tests unitaires :

```bash
python -m pytest tests/test_rules.py -v
```

Vérifier la syntaxe de la configuration Docker :

```bash
docker compose config --quiet
```

## 9. Sécurité

Le projet intègre plusieurs mesures de sécurité :

- Authentification obligatoire pour accéder au tableau de bord et aux API protégées.
- Broker MQTT avec authentification et accès anonyme désactivé.
- Secrets stockés dans des fichiers d'environnement exclus du dépôt Git.
- Cookies de session HttpOnly avec SameSite Strict.
- Validation des messages MQTT reçus.
- Persistance des données dans des volumes Docker.

## 10. Améliorations futures

- Intégration de capteurs physiques réels.
- Déploiement sur une plateforme Cloud.
- Ajout de notifications en temps réel.
- Amélioration des statistiques et de l'analyse historique.
- Ajout de mécanismes avancés de détection des anomalies.

---

**Projet réalisé dans le cadre du module Cloud Computing et IoT – S5.**