
import json
import os
import uuid
from datetime import datetime

import paho.mqtt.client as mqtt
from dotenv import load_dotenv

from backend.database import SessionLocal
from backend.models import Measurement, Alert, Room, Actuator, Command


# Charger les variables du fichier .env
load_dotenv()


# Configuration MQTT
MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")


# Topics MQTT
TELEMETRY_TOPIC = "smartenv/rooms/+/processed"

ACTUATOR_STATE_TOPIC = (
    "smartenv/rooms/+/actuators/ventilation/state"
)


# Salles autorisées
ROOMS = ["room_A", "room_B", "room_C"]


# Vérifier la configuration MQTT
if not MQTT_USERNAME or not MQTT_PASSWORD:
    raise ValueError(
        "Configuration MQTT manquante dans le fichier .env"
    )


def parse_timestamp(value):
    """Convertir un timestamp ISO en datetime."""

    if not isinstance(value, str):
        raise ValueError("Timestamp incorrect")

    return datetime.fromisoformat(
        value.replace("Z", "+00:00")
    )


def on_connect(client, userdata, flags, reason_code, properties):
    """Connexion et abonnement MQTT."""

    if reason_code == 0:
        print("Backend connecté au broker MQTT !")

        client.subscribe(TELEMETRY_TOPIC, qos=1)
        client.subscribe(ACTUATOR_STATE_TOPIC, qos=1)

        print(f"Abonnement : {TELEMETRY_TOPIC}")
        print(f"Abonnement : {ACTUATOR_STATE_TOPIC}")

    else:
        print(f"Erreur de connexion MQTT : {reason_code}")


def save_measurement(data, topic):
    """Enregistrer les mesures et créer les alertes lors des changements d'état."""

    db = SessionLocal()

    try:
        if not isinstance(data, dict):
            print("Message invalide : format incorrect.")
            return

        required_fields = [
            "device_id",
            "room_id",
            "timestamp",
            "temperature",
            "humidity",
            "co2",
            "status"
        ]

        if not all(field in data for field in required_fields):
            print("Message invalide : champs manquants.")
            return

        room_id = data["room_id"]
        status = data["status"]

        # Vérifier les identifiants
        if (
            not isinstance(data["device_id"], str)
            or not data["device_id"]
            or room_id not in ROOMS
        ):
            print("Message invalide : identifiants incorrects.")
            return

        # Vérifier la correspondance entre topic et salle
        topic_room = topic.split("/")[2]

        if topic_room != room_id:
            print("Message invalide : salle et topic différents.")
            return

        # Vérifier les types des mesures
        if (
            isinstance(data["temperature"], bool)
            or not isinstance(data["temperature"], (int, float))
            or isinstance(data["humidity"], bool)
            or not isinstance(data["humidity"], (int, float))
            or isinstance(data["co2"], bool)
            or not isinstance(data["co2"], int)
        ):
            print("Message invalide : mesures incorrectes.")
            return

        # Vérifier les limites des mesures
        if (
            not -20 <= data["temperature"] <= 60
            or not 0 <= data["humidity"] <= 100
            or not 0 <= data["co2"] <= 10000
        ):
            print("Message invalide : valeurs hors limites.")
            return

        # Vérifier l'état
        if status not in ["NORMAL", "ATTENTION", "CRITICAL"]:
            print("Message invalide : état inconnu.")
            return

        # Vérifier que la salle existe
        room = db.query(Room).filter_by(
            room_id=room_id
        ).first()

        if room is None:
            print("Erreur : salle inconnue.")
            return

        # Vérifier le timestamp
        timestamp = parse_timestamp(data["timestamp"])

        # Récupérer la dernière mesure de cette salle
        previous_measurement = (
            db.query(Measurement)
            .filter_by(room_id=room_id)
            .order_by(
                Measurement.timestamp.desc(),
                Measurement.id.desc()
            )
            .first()
        )

        previous_status = (
            previous_measurement.status
            if previous_measurement is not None
            else None
        )

        # Créer une nouvelle mesure
        measurement = Measurement(
            device_id=data["device_id"],
            room_id=room_id,
            timestamp=timestamp,
            temperature=float(data["temperature"]),
            humidity=float(data["humidity"]),
            co2=data["co2"],
            status=status
        )

        db.add(measurement)

        # Détecter le changement d'état
        status_changed = previous_status != status

        # Créer une alerte uniquement lors d'un changement vers ATTENTION ou CRITICAL
        if status_changed and status in ["ATTENTION", "CRITICAL"]:

            alert = Alert(
                room_id=room_id,
                message=(
                    f"Etat {status} - "
                    f"Température : {data['temperature']} °C, "
                    f"Humidité : {data['humidity']} %, "
                    f"CO2 : {data['co2']} ppm"
                ),
                severity=status,
                timestamp=timestamp
            )

            db.add(alert)

        # Enregistrer les données
        db.commit()

        print("\n========== BACKEND - DATA STORAGE ==========")
        print(f"Salle          : {room_id}")
        print(f"Temperature    : {data['temperature']} °C")
        print(f"Humidity       : {data['humidity']} %")
        print(f"CO2            : {data['co2']} ppm")
        print(f"Ancien état    : {previous_status}")
        print(f"Nouvel état    : {status}")
        print("Mesure enregistrée dans SQLite.")

        if status_changed and status in ["ATTENTION", "CRITICAL"]:
            print("Nouvelle alerte enregistrée dans SQLite.")

        elif status_changed and status == "NORMAL":
            print("Retour à l'état NORMAL.")

        else:
            print("Aucun changement d'état : pas de nouvelle alerte.")

    except (ValueError, TypeError, AttributeError):
        db.rollback()
        print("Erreur : données reçues incorrectes.")

    except Exception as error:
        db.rollback()
        print(f"Erreur stockage mesures : {error}")

    finally:
        db.close()


def save_actuator_state(data, topic):
    """Mettre à jour l'actionneur et enregistrer son changement."""

    db = SessionLocal()

    try:
        if not isinstance(data, dict):
            print("État invalide : format incorrect.")
            return

        required_fields = [
            "actuator_id",
            "room_id",
            "state",
            "mode",
            "timestamp"
        ]

        if not all(field in data for field in required_fields):
            print("État invalide : champs manquants.")
            return

        room_id = data["room_id"]
        state = data["state"]
        mode = data["mode"]
        actuator_id = data["actuator_id"]

        # Vérifier la salle
        if room_id not in ROOMS:
            print("État ignoré : salle inconnue.")
            return

        # Vérifier la correspondance du topic
        topic_room = topic.split("/")[2]

        if topic_room != room_id:
            print("État invalide : salle et topic différents.")
            return

        # Vérifier l'identifiant de l'actionneur
        if actuator_id != f"ventilation_{room_id}":
            print("État invalide : identifiant actionneur incorrect.")
            return

        # Vérifier l'état
        if state not in ["ON", "OFF"]:
            print("État invalide : commande inconnue.")
            return

        # Vérifier le mode
        if mode not in ["AUTO", "MANUAL"]:
            print("État invalide : mode inconnu.")
            return

        # Vérifier le timestamp
        timestamp = parse_timestamp(data["timestamp"])

        # Vérifier l'existence de la salle
        room = db.query(Room).filter_by(
            room_id=room_id
        ).first()

        if room is None:
            print("Erreur : salle inconnue.")
            return

        # Rechercher l'actionneur
        actuator = db.query(Actuator).filter_by(
            actuator_id=actuator_id,
            room_id=room_id
        ).first()

        if actuator is None:
            print("Erreur : actionneur non enregistré.")
            return

        previous_state = actuator.state

        # Mettre à jour l'état réel confirmé
        actuator.state = state
        actuator.mode = mode

        # Enregistrer uniquement les changements d'état
        if previous_state != state:

            command = Command(
                command_id=str(uuid.uuid4()),
                room_id=room_id,
                actuator_id=actuator_id,
                action=state,
                mode=mode,
                reason="Changement d'état confirmé par l'actionneur",
                timestamp=timestamp
            )

            db.add(command)

        # Enregistrer les modifications
        db.commit()

        print("\n========== BACKEND - ACTUATOR STATE ==========")
        print(f"Salle           : {room_id}")
        print(f"Actionneur      : {actuator_id}")
        print(f"Ancien état     : {previous_state}")
        print(f"Nouvel état     : {state}")
        print(f"Mode            : {mode}")
        print("État enregistré dans SQLite.")

        if previous_state != state:
            print("Changement enregistré dans Commands.")
        else:
            print("Aucun changement d'état.")

    except (ValueError, TypeError, AttributeError):
        db.rollback()
        print("Erreur : confirmation actionneur incorrecte.")

    except Exception as error:
        db.rollback()
        print(f"Erreur stockage actionneur : {error}")

    finally:
        db.close()


def on_message(client, userdata, message):
    """Traiter les messages MQTT selon leur topic."""

    try:
        payload = message.payload.decode("utf-8")
        data = json.loads(payload)

        if message.topic.endswith("/processed"):
            save_measurement(data, message.topic)

        elif message.topic.endswith("/actuators/ventilation/state"):
            save_actuator_state(data, message.topic)

        else:
            print("Topic MQTT non reconnu :", message.topic)

    except (json.JSONDecodeError, UnicodeDecodeError):
        print("Erreur : message JSON invalide.")

    except Exception as error:
        print(f"Erreur réception MQTT : {error}")


def main():
    """Démarrer le service Backend MQTT."""

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="smartenv_backend"
    )

    client.username_pw_set(
        MQTT_USERNAME,
        MQTT_PASSWORD
    )

    client.on_connect = on_connect
    client.on_message = on_message

    try:
        print("Démarrage du Backend MQTT...")

        client.connect(
            MQTT_BROKER,
            MQTT_PORT,
            60
        )

        client.loop_forever()

    except KeyboardInterrupt:
        print("\nArrêt du Backend MQTT.")

    except Exception as error:
        print(f"Erreur de connexion Backend : {error}")

    finally:
        client.disconnect()


if __name__ == "__main__":
    main()
