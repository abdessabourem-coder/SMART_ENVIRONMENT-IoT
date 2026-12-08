
import os
import json
from datetime import datetime, timezone

import paho.mqtt.client as mqtt
from dotenv import load_dotenv

# Charger la configuration
load_dotenv()

MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

ROOMS = ["room_A", "room_B", "room_C"]

# État initial des actionneurs
actuator_states = {
    room_id: "OFF" for room_id in ROOMS
}

# Topic des commandes
def command_topic(room_id):
    return (
        f"smartenv/rooms/{room_id}/"
        "actuators/ventilation/command"
    )

# Topic de confirmation d'état
def state_topic(room_id):
    return (
        f"smartenv/rooms/{room_id}/"
        "actuators/ventilation/state"
    )

# Envoyer la confirmation au Backend
def publish_state(client, room_id, state):

    payload = {
        "actuator_id": f"ventilation_{room_id}",
        "room_id": room_id,
        "state": state,
        "mode": "AUTO",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

    client.publish(
        state_topic(room_id),
        json.dumps(payload),
        qos=1
    )

    print(f"Confirmation envoyée : {state_topic(room_id)}")

# Connexion MQTT
def on_connect(client, userdata, flags, reason_code, properties):

    if reason_code == 0:
        print("Actuators connectés au broker MQTT !")

        for room_id in ROOMS:
            topic = command_topic(room_id)
            client.subscribe(topic, qos=1)
            print(f"Abonnement : {topic}")

    else:
        print(f"Erreur de connexion MQTT : {reason_code}")

# Réception des commandes
def on_message(client, userdata, message):

    try:
        room_id = message.topic.split("/")[2]
        command = message.payload.decode("utf-8").strip().upper()

        if room_id not in ROOMS:
            print("Commande ignorée : salle inconnue.")
            return

        if command not in ["ON", "OFF"]:
            print("Commande invalide :", command)
            return

        # Simuler l'exécution de la commande
        actuator_states[room_id] = command

        print("\n========== ACTUATOR ==========")
        print(f"Salle       : {room_id}")
        print(f"Ventilation : {command}")
        print("État mis à jour avec succès !")

        # Confirmer le nouvel état au Backend
        publish_state(client, room_id, command)

    except Exception as error:
        print(f"Erreur Actuator : {error}")

# Programme principal
def main():

    if not MQTT_USERNAME or not MQTT_PASSWORD:
        raise ValueError(
            "Configuration MQTT manquante dans .env"
        )

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="smartenv_actuators"
    )

    client.username_pw_set(
        MQTT_USERNAME,
        MQTT_PASSWORD
    )

    client.on_connect = on_connect
    client.on_message = on_message

    try:
        print("Démarrage des Actuators...")

        client.connect(MQTT_BROKER, MQTT_PORT, 60)
        client.loop_forever()

    except KeyboardInterrupt:
        print("\nArrêt des Actuators.")

    except Exception as error:
        print(f"Erreur MQTT : {error}")

    finally:
        client.disconnect()

if __name__ == "__main__":
    main()