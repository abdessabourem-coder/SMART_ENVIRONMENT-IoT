# Architecture technique – SMART_ENVIRONMENT

## 1. Vue générale

SMART_ENVIRONMENT est une application IoT distribuée qui surveille les conditions environnementales de trois salles simulées.

L'architecture est organisée en quatre couches :
- Couche objets : capteurs et actionneurs simulés.
- Couche Edge : passerelle de traitement local.
- Couche plateforme : broker MQTT, backend et base de données.
- Couche application : tableau de bord Web.

## 2. Architecture des services

Le système contient six services Docker :

| Service      |                 Rôle                      |
|--------------|-------------------------------------------|
| mosquitto    | Broker de communication MQTT              |
| sensors      | Simulation des capteurs                   |
| gateway      | Validation et traitement Edge             |
| actuators    | Simulation des systèmes de ventilation    |
| mqtt_handler | Réception et stockage des événements MQTT |
| backend      | API FastAPI et application Web            |
|----------------------------------------------------------|
## 3. Flux des données

### 3.1 Transmission des mesures

1. Les capteurs génèrent périodiquement des mesures.
2. Les données sont publiées au format JSON via MQTT.
3. Mosquitto transmet les messages à la passerelle.
4. La passerelle valide les données et détermine l'état environnemental.
5. Les données traitées sont publiées sur les topics MQTT appropriés.
6. Le service mqtt_handler reçoit les données et les enregistre dans SQLite.
7. Le tableau de bord récupère les données à travers l'API FastAPI.

### 3.2 Transmission des commandes

1. La passerelle analyse les mesures de CO₂.
2. Si le CO₂ dépasse 1500 ppm, elle demande l'activation de la ventilation.
3. Si le CO₂ descend sous 1000 ppm, elle demande sa désactivation.
4. Entre les deux seuils, l'état précédent est conservé.
5. L'actionneur reçoit la commande MQTT et publie son nouvel état.

## 4. Communication MQTT

Le protocole MQTT est utilisé pour les échanges entre les services IoT.

Topics principaux :

| Topicv                                                   |        Description           |
|----------------------------------------------------------|------------------------------|
| `smartenv/rooms/+/sensors/telemetry`                     | Mesures des capteurs         |
| `smartenv/rooms/{room_id}/processed`                     | Données traitées             |
| `smartenv/rooms/{room_id}/actuators/ventilation/command` | Commandes de ventilation     |
| `smartenv/rooms/{room_id}/actuators/ventilation/state`   | État des actionneurs         |
| `smartenv/rooms/{room_id}/alerts`                        | Topic prévu pour les alertes |
|-----------------------------------------------------------------------------------------|

Les messages de télémétrie utilisent le format JSON et contiennent notamment l'identifiant du capteur, l'identifiant de la salle, l'horodatage, la température, l'humidité et le CO₂.

## 5. Traitement Edge

La passerelle Edge exécute les opérations suivantes :
- Vérification de la structure et des valeurs des messages.
- Classification de l'environnement en NORMAL, ATTENTION ou CRITICAL.
- Application des règles automatiques de ventilation.
- Suppression des commandes identiques successives afin de limiter les messages inutiles.

Les seuils sont définis dans le code du projet à des fins de simulation pédagogique.

## 6. Stockage des données

SQLite est utilisé pour stocker les informations du système.

Les principales entités sont :
- Room : informations sur les salles.
- Measurement : historique des mesures.
- Alert : alertes environnementales.
- Actuator : état des actionneurs.
- Command : historique des commandes.

Un volume Docker nommé assure la persistance de la base de données.

## 7. Interface et API

FastAPI fournit les endpoints nécessaires à l'authentification, à la consultation des salles, des mesures, des alertes, des actionneurs et des commandes.

L'interface Web est développée avec HTML, CSS et JavaScript. Elle permet de visualiser les indicateurs, les graphiques et les événements récents.

## 8. Conteneurisation

Docker Compose orchestre les six services sur un réseau privé de type bridge.

Les données persistantes sont conservées dans des volumes Docker. Les paramètres sensibles sont fournis par les fichiers d'environnement et ne doivent pas être publiés dans le dépôt Git.

## 9. Sécurité

Les principales mesures appliquées sont :
- Authentification MQTT.
- Désactivation des connexions MQTT anonymes.
- Authentification administrateur pour les ressources protégées.
- Cookies HttpOnly et SameSite Strict.
- Variables sensibles externalisées.
- Validation des messages reçus.
