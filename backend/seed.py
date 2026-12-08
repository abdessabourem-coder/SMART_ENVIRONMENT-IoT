
from backend.database import SessionLocal
from backend.models import Room, Actuator

# Les salles du projet
ROOMS = [
    {
        "room_id": "room_A",
        "name": "Salle A",
        "room_type": "Classroom",
        "capacity": 40
    },
    {
        "room_id": "room_B",
        "name": "Salle B",
        "room_type": "Office",
        "capacity": 15
    },
    {
        "room_id": "room_C",
        "name": "Salle C",
        "room_type": "Computer Lab",
        "capacity": 25
    }
]


def initialize_database():
    db = SessionLocal()

    try:
        for room_data in ROOMS:

            # Vérifier si la salle existe
            room = db.query(Room).filter_by(
                room_id=room_data["room_id"]
            ).first()

            if room is None:
                room = Room(**room_data)
                db.add(room)
                db.flush()
                print(f"{room_data['name']} ajoutée.")
            else:
                print(f"{room_data['name']} existe déjà.")

            # Créer un actionneur pour chaque salle
            actuator_id = f"ventilation_{room_data['room_id']}"

            actuator = db.query(Actuator).filter_by(
                actuator_id=actuator_id
            ).first()

            if actuator is None:
                new_actuator = Actuator(
                    actuator_id=actuator_id,
                    room_id=room_data["room_id"],
                    actuator_type="ventilation",
                    state="OFF",
                    mode="AUTO"
                )

                db.add(new_actuator)
                print(f"Actionneur {actuator_id} ajouté.")

            else:
                print(f"Actionneur {actuator_id} existe déjà.")

        db.commit()
        print("\nInitialisation des salles et actionneurs terminée !")

    except Exception as error:
        db.rollback()
        print(f"Erreur : {error}")

    finally:
        db.close()


if __name__ == "__main__":
    initialize_database()
