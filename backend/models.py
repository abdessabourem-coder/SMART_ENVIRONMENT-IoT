
from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    Integer,
    String,
    Float,
    DateTime,
    ForeignKey,
    Text
)

from backend.database import Base


# Table des salles
class Room(Base):
    __tablename__ = "rooms"

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(String, unique=True, nullable=False)
    name = Column(String, nullable=False)
    room_type = Column(String)
    capacity = Column(Integer)


# Table des mesures
class Measurement(Base):
    __tablename__ = "measurements"

    id = Column(Integer, primary_key=True, index=True)
    device_id = Column(String, nullable=False)
    room_id = Column(String, ForeignKey("rooms.room_id"), nullable=False)

    timestamp = Column(DateTime(timezone=True), nullable=False)
    temperature = Column(Float, nullable=False)
    humidity = Column(Float, nullable=False)
    co2 = Column(Integer, nullable=False)

    status = Column(String, nullable=False)


# Table des alertes
class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    room_id = Column(String, ForeignKey("rooms.room_id"), nullable=False)

    message = Column(Text, nullable=False)
    severity = Column(String, nullable=False)

    timestamp = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )


# Table des actionneurs
class Actuator(Base):
    __tablename__ = "actuators"

    id = Column(Integer, primary_key=True, index=True)
    actuator_id = Column(String, unique=True, nullable=False)

    room_id = Column(String, ForeignKey("rooms.room_id"), nullable=False)

    actuator_type = Column(String, default="ventilation")
    state = Column(String, default="OFF")
    mode = Column(String, default="AUTO")


# Table des commandes
class Command(Base):
    __tablename__ = "commands"

    id = Column(Integer, primary_key=True, index=True)
    command_id = Column(String, unique=True, nullable=False)

    room_id = Column(String, ForeignKey("rooms.room_id"), nullable=False)
    actuator_id = Column(String, nullable=False)

    action = Column(String, nullable=False)
    mode = Column(String, nullable=False)
    reason = Column(Text)

    timestamp = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc)
    )
