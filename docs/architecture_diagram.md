# Architecture Diagram – SMART_ENVIRONMENT

```mermaid
flowchart TB
    subgraph OBJECTS["1. Couche objets"]
        S["Sensors Simulator<br/>3 salles : A, B, C<br/>Température, Humidité, CO2"]
        A["Actuators Simulator<br/>Ventilation des 3 salles"]
    end

    subgraph EDGE["2. Couche Edge"]
        G["Gateway<br/>Validation des mesures<br/>Classification NORMAL / ATTENTION / CRITICAL<br/>Règles automatiques"]
    end

    subgraph PLATFORM["3. Couche plateforme"]
        M["Mosquitto<br/>Broker MQTT"]
        H["MQTT Handler<br/>Réception et validation<br/>des événements"]
        DB[("SQLite<br/>Rooms, Measurements,<br/>Alerts, Actuators, Commands")]
        B["Backend FastAPI<br/>API REST<br/>Authentification"]
    end

    subgraph APPLICATION["4. Couche application"]
        D["Dashboard Web<br/>HTML / CSS / JavaScript<br/>Graphiques et alertes"]
    end

    S -->|"MQTT : telemetry (JSON)"| M
    M -->|"Telemetry"| G
    G -->|"MQTT : données traitées"| M
    G -->|"MQTT : commandes ON / OFF"| M
    M -->|"Commandes ventilation"| A
    A -->|"MQTT : état de l'actionneur"| M
    M -->|"Données traitées + états"| H
    H -->|"Enregistrement"| DB
    B <-->|"Lecture des données"| DB
    D <-->|"HTTP / REST API"| B
```
