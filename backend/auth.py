
import os
from datetime import datetime, timedelta, timezone

import jwt
from dotenv import load_dotenv
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from pwdlib import PasswordHash

load_dotenv()

# Configuration JWT
SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Configuration administrateur
ADMIN_USERNAME = os.getenv("ADMIN_USERNAME")
ADMIN_PASSWORD_HASH = os.getenv("ADMIN_PASSWORD_HASH")

# Vérification de la configuration
if not SECRET_KEY or not ADMIN_USERNAME or not ADMIN_PASSWORD_HASH:
    raise RuntimeError(
        "Configuration JWT ou administrateur manquante dans .env"
    )

password_hash = PasswordHash.recommended()

# Bearer token optionnel pour garder la compatibilité Swagger
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/login",
    auto_error=False
)


def authenticate_user(username: str, password: str):
    """Vérifier les identifiants de l'administrateur."""

    if username != ADMIN_USERNAME:
        return False

    if not password_hash.verify(password, ADMIN_PASSWORD_HASH):
        return False

    return username


def create_access_token(username: str):
    """Créer un JWT valable pendant 30 minutes."""

    expiration = datetime.now(timezone.utc) + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    payload = {
        "sub": username,
        "exp": expiration
    }

    return jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )


def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme)
):
    """Vérifier le JWT depuis Bearer ou HttpOnly Cookie."""

    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Token invalide ou expiré",
        headers={"WWW-Authenticate": "Bearer"}
    )

    # Priorité au Bearer token, sinon utiliser le Cookie
    access_token = token or request.cookies.get("access_token")

    if not access_token:
        raise credentials_exception

    try:
        payload = jwt.decode(
            access_token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        username = payload.get("sub")

        if username != ADMIN_USERNAME:
            raise credentials_exception

        return username

    except jwt.InvalidTokenError:
        raise credentials_exception
