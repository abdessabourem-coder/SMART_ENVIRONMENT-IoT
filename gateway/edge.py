
import json
import os
from datetime import datetime

import paho.mqtt.client as mqtt
from dotenv import load_dotenv

from backend.rules import classify_room


# Charger les variables depuis .env
load_dotenv()


# Configuration MQTT
MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")


# Configuration des salles
ROOMS = ["room_A", "room_B", "room_C"]


# Topic des capteurs
MQTT_TOPIC = "smartenv/rooms/+/sensors/telemetry"


# Mémoriser la dernière commande envoyée pour chaque salle
ventilation_states = {
    room_id: None for room_id in ROOMS
}


def validate_measurements(data):
    """Vérifier la validité des mesures."""

    if not isinstance(data, dict):
        return False

    required_fields = [
        "device_id",
        "room_id",
        "timestamp",
        "temperature",
        "humidity",
        "co2"
    ]

    for field in required_fields:
        if field not in data:
            return False

    try:
        if not isinstance(data["device_id"], str) or not data["device_id"]:
            return False

        if data["room_id"] not in ROOMS:
            return False

        if not isinstance(data["timestamp"], str):
            return False

        if (
            isinstance(data["temperature"], bool)
            or not isinstance(data["temperature"], (int, float))
        ):
            return False

        if (
            isinstance(data["humidity"], bool)
            or not isinstance(data["humidity"], (int, float))
        ):
            return False

        if (
            isinstance(data["co2"], bool)
            or not isinstance(data["co2"], int)
        ):
            return False

        if not 0 <= data["humidity"] <= 100:
            return False

        if not -20 <= data["temperature"] <= 60:
            return False

        if not 0 <= data["co2"] <= 10000:
            return False

        datetime.fromisoformat(
            data["timestamp"].replace("Z", "+00:00")
        )

        return True

    except (ValueError, TypeError, AttributeError):
        return False


def control_ventilation(client, room_id, co2):
    """Commander automatiquement la ventilation."""

    if co2 > 1500:
        command = "ON"

    elif co2 < 1000:
        command = "OFF"

    else:
        print(
            "CO2 dans la zone intermédiaire : "
            "état de ventilation conservé."
        )
        return

    # Éviter de renvoyer la même commande
    if ventilation_states[room_id] == command:
        print(f"Ventilation déjà {command} pour {room_id}.")
        return

    topic = (
        f"smartenv/rooms/{room_id}/"
        "actuators/ventilation/command"
    )

    result = client.publish(
        topic,
        command,
        qos=1
    )

    if result.rc == mqtt.MQTT_ERR_SUCCESS:

        ventilation_states[room_id] = command

        print("\n========== AUTOMATIC CONTROL ==========")
        print(f"Salle       : {room_id}")
        print(f"CO2         : {co2} ppm")
        print(f"Commande    : VENTILATION {command}")
        print("Commande envoyée à l'Actuator.")

    else:
        print("Erreur : commande ventilation non envoyée.")


def on_connect(client, userdata, flags, reason_code, properties):

    if reason_code == 0:

        print("Gateway connectée au broker MQTT !")

        client.subscribe(
            MQTT_TOPIC,
            qos=1
        )

        print(f"Abonnement au topic : {MQTT_TOPIC}")

    else:
        print(f"Erreur MQTT : {reason_code}")


def on_message(client, userdata, message):

    try:
        payload = message.payload.decode("utf-8")
        data = json.loads(payload)

        # Vérifier les données reçues
        if not validate_measurements(data):
            print("Message invalide : données rejetées.")
            return

        # Vérifier la cohérence entre topic et room_id
        topic_room = message.topic.split("/")[2]

        if topic_room != data["room_id"]:
            print(
                "Message rejeté : "
                "salle incorrecte dans le topic."
            )
            return

        # Classification via backend.rules
        status = classify_room(
            temperature=data["temperature"],
            humidity=data["humidity"],
            co2=data["co2"]
        )

        # Affichage Edge Processing
        print("\n========== GATEWAY - EDGE PROCESSING ==========")
        print(f"Salle       : {data['room_id']}")
        print(f"Temperature : {data['temperature']} °C")
        print(f"Humidity    : {data['humidity']} %")
        print(f"CO2         : {data['co2']} ppm")
        print(f"Etat        : {status}")

        # Préparer les données traitées
        processed_data = data.copy()
        processed_data["status"] = status

        # Envoyer les données vers le Backend
        backend_topic = (
            f"smartenv/rooms/{data['room_id']}/processed"
        )

        result = client.publish(
            backend_topic,
            json.dumps(processed_data),
            qos=1
        )

        if result.rc == mqtt.MQTT_ERR_SUCCESS:
            print("Données traitées envoyées au Backend.")
        else:
            print("Erreur lors de l'envoi au Backend.")

        # Contrôle automatique de la ventilation
        control_ventilation(
            client,
            data["room_id"],
            data["co2"]
        )

    except (json.JSONDecodeError, UnicodeDecodeError):
        print("Erreur : message JSON invalide.")

    except Exception as error:
        print(f"Erreur de traitement : {error}")


def main():

    if not MQTT_USERNAME or not MQTT_PASSWORD:
        raise ValueError(
            "Configuration MQTT manquante dans .env"
        )

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="smartenv_gateway"
    )

    client.username_pw_set(
        MQTT_USERNAME,
        MQTT_PASSWORD
    )

    client.on_connect = on_connect
    client.on_message = on_message

    try:
        print("Démarrage du Gateway...")

        client.connect(
            MQTT_BROKER,
            MQTT_PORT,
            60
        )

        client.loop_forever()

    except KeyboardInterrupt:
        print("\nArrêt du Gateway.")

    except Exception as error:
        print(f"Erreur de connexion : {error}")

    finally:
        client.disconnect()


if __name__ == "__main__":
    main()
