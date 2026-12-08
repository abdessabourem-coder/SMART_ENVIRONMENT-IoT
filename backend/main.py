
import os
from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException, Response
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from backend.database import get_db
from backend.models import Room, Measurement, Alert, Actuator, Command

from backend.auth import (
    authenticate_user,
    create_access_token,
    get_current_user
)

# ==========================================
# CONFIGURATION
# ==========================================

app = FastAPI(
    title="SMART_ENVIRONMENT API",
    description="API de surveillance intelligente des salles",
    version="1.0.0"
)

BASE_DIR = Path(__file__).resolve().parent.parent
DASHBOARD_DIR = BASE_DIR / "dashboard"

COOKIE_SECURE = os.getenv("COOKIE_SECURE", "false").lower() == "true"
COOKIE_NAME = "access_token"
COOKIE_MAX_AGE = 30 * 60

# ==========================================
# FRONTEND - STATIC FILES
# ==========================================

app.mount(
    "/static",
    StaticFiles(directory=DASHBOARD_DIR),
    name="static"
)

@app.get("/login-page")
def login_page():
    return FileResponse(DASHBOARD_DIR / "login.html")

@app.get("/dashboard")
def dashboard_page(
    current_user: str = Depends(get_current_user)
):
    return FileResponse(
        DASHBOARD_DIR / "index.html",
        headers={"Cache-Control": "no-store"}
    )

# ==========================================
# AUTHENTIFICATION
# ==========================================

@app.post("/login")
def login(
    response: Response,
    form_data: OAuth2PasswordRequestForm = Depends()
):
    user = authenticate_user(
        form_data.username,
        form_data.password
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Nom d'utilisateur ou mot de passe incorrect"
        )

    token = create_access_token(user)

    # Cookie sécurisé pour le Dashboard
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict",
        max_age=COOKIE_MAX_AGE,
        path="/"
    )

    return {
        "message": "Connexion réussie"
    }

# ==========================================
# TOKEN BEARER POUR SWAGGER
# ==========================================

@app.post("/token")
def generate_token(
    form_data: OAuth2PasswordRequestForm = Depends()
):
    user = authenticate_user(
        form_data.username,
        form_data.password
    )

    if not user:
        raise HTTPException(
            status_code=401,
            detail="Nom d'utilisateur ou mot de passe incorrect"
        )

    token = create_access_token(user)

    return {
        "access_token": token,
        "token_type": "bearer"
    }

# ==========================================
# DÉCONNEXION
# ==========================================

@app.post("/logout")
def logout(response: Response):
    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        httponly=True,
        secure=COOKIE_SECURE,
        samesite="strict"
    )

    return {
        "message": "Déconnexion réussie"
    }

# ==========================================
# ROUTE PRINCIPALE
# ==========================================

@app.get("/")
def home():
    return {
        "project": "SMART_ENVIRONMENT",
        "message": "API opérationnelle",
        "version": "1.0.0"
    }

# ==========================================
# RÉCUPÉRER LES SALLES
# ==========================================

@app.get("/rooms")
def get_rooms(
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    rooms = db.query(Room).all()

    return [
        {
            "room_id": room.room_id,
            "name": room.name,
            "room_type": room.room_type,
            "capacity": room.capacity
        }
        for room in rooms
    ]

# ==========================================
# RÉCUPÉRER LES MESURES
# ==========================================

@app.get("/measurements")
def get_measurements(
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    measurements = (
        db.query(Measurement)
        .order_by(Measurement.timestamp.desc())
        .limit(100)
        .all()
    )

    return [
        {
            "id": item.id,
            "device_id": item.device_id,
            "room_id": item.room_id,
            "timestamp": item.timestamp,
            "temperature": item.temperature,
            "humidity": item.humidity,
            "co2": item.co2,
            "status": item.status
        }
        for item in measurements
    ]

# ==========================================
# RÉCUPÉRER LES ALERTES
# ==========================================

@app.get("/alerts")
def get_alerts(
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    alerts = (
        db.query(Alert)
        .order_by(Alert.timestamp.desc())
        .limit(100)
        .all()
    )

    return [
        {
            "id": item.id,
            "room_id": item.room_id,
            "message": item.message,
            "severity": item.severity,
            "timestamp": item.timestamp
        }
        for item in alerts
    ]

# ==========================================
# RÉCUPÉRER LES ACTIONNEURS
# ==========================================

@app.get("/actuators")
def get_actuators(
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    actuators = db.query(Actuator).all()

    return [
        {
            "actuator_id": item.actuator_id,
            "room_id": item.room_id,
            "actuator_type": item.actuator_type,
            "state": item.state,
            "mode": item.mode
        }
        for item in actuators
    ]

# ==========================================
# HISTORIQUE DES COMMANDES
# ==========================================

@app.get("/commands")
def get_commands(
    db: Session = Depends(get_db),
    current_user: str = Depends(get_current_user)
):
    commands = (
        db.query(Command)
        .order_by(Command.timestamp.desc())
        .limit(100)
        .all()
    )

    return [
        {
            "command_id": item.command_id,
            "room_id": item.room_id,
            "actuator_id": item.actuator_id,
            "action": item.action,
            "mode": item.mode,
            "reason": item.reason,
            "timestamp": item.timestamp
        }
        for item in commands
    ]