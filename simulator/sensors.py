
import os
import json
import time
import random

from datetime import datetime, timezone

import paho.mqtt.client as mqtt
from dotenv import load_dotenv

# Charger les variables d'environnement
load_dotenv()

# Configuration MQTT
MQTT_BROKER = os.getenv("MQTT_BROKER", "localhost")
MQTT_PORT = int(os.getenv("MQTT_PORT", "1883"))
MQTT_USERNAME = os.getenv("MQTT_USERNAME")
MQTT_PASSWORD = os.getenv("MQTT_PASSWORD")

# Configuration des salles
ROOMS = [
    {
        "room_id": "room_A",
        "name": "Salle A",
        "type": "Classroom",
        "capacity": 40
    },
    {
        "room_id": "room_B",
        "name": "Salle B",
        "type": "Office",
        "capacity": 15
    },
    {
        "room_id": "room_C",
        "name": "Salle C",
        "type": "Computer Lab",
        "capacity": 25
    }
]

def generate_measurements(room):
    """Générer des mesures environnementales simulées."""

    return {
        "device_id": f"sensor_{room['room_id']}",
        "room_id": room["room_id"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "temperature": round(random.uniform(18, 35), 2),
        "humidity": round(random.uniform(30, 80), 2),
        "co2": random.randint(400, 2000)
    }

def on_connect(client, userdata, flags, reason_code, properties):
    """Callback de connexion MQTT."""

    if reason_code == 0:
        print("Connexion MQTT réussie !", flush=True)
    else:
        print(
            f"Erreur de connexion MQTT : {reason_code}",
            flush=True
        )

def simulate_sensors():

    if not MQTT_USERNAME or not MQTT_PASSWORD:
        raise RuntimeError("Configuration MQTT manquante dans .env")

    client = mqtt.Client(
        mqtt.CallbackAPIVersion.VERSION2,
        client_id="smartenv_sensors"
    )

    client.username_pw_set(MQTT_USERNAME, MQTT_PASSWORD)
    client.on_connect = on_connect

    loop_started = False

    print("Démarrage du simulateur Sensors...", flush=True)
    print(f"Broker MQTT : {MQTT_BROKER}:{MQTT_PORT}", flush=True)

    try:
        while True:

            # Connexion ou reconnexion au Broker
            if not client.is_connected():

                try:
                    print(
                        "Tentative de connexion MQTT...",
                        flush=True
                    )

                    client.connect(MQTT_BROKER, MQTT_PORT, 60)

                    if not loop_started:
                        client.loop_start()
                        loop_started = True

                    # Attendre la confirmation de connexion
                    for _ in range(50):
                        if client.is_connected():
                            break
                        time.sleep(0.2)

                    if not client.is_connected():
                        print(
                            "Broker non disponible, nouvelle tentative...",
                            flush=True
                        )
                        time.sleep(5)
                        continue

                except (OSError, mqtt.MqttError) as error:
                    print(
                        f"Erreur MQTT : {error}",
                        flush=True
                    )
                    time.sleep(5)
                    continue

            # Envoi des mesures
            print(
                "\n========== ENVOI DES MESURES MQTT ==========",
                flush=True
            )

            for room in ROOMS:

                if not client.is_connected():
                    break

                measurements = generate_measurements(room)

                topic = (
                    f"smartenv/rooms/{room['room_id']}"
                    "/sensors/telemetry"
                )

                payload = json.dumps(measurements)

                result = client.publish(
                    topic,
                    payload,
                    qos=1
                )

                if result.rc == mqtt.MQTT_ERR_SUCCESS:
                    print(
                        f"{room['name']} : données envoyées",
                        flush=True
                    )
                    print(f"Topic : {topic}", flush=True)
                    print(payload, flush=True)

                else:
                    print(
                        f"Échec d'envoi pour {room['name']}",
                        flush=True
                    )

            time.sleep(5)

    except KeyboardInterrupt:
        print("\nArrêt de la simulation.", flush=True)

    finally:
        if loop_started:
            client.loop_stop()

        if client.is_connected():
            client.disconnect()

if __name__ == "__main__":
    simulate_sensors()