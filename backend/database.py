
from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# Chemin de la base de données SQLite
DATABASE_URL = "sqlite:///./database/smart_environment.db"

# Création de la connexion
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Gestion des sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)


# Classe de base des modèles
class Base(DeclarativeBase):
    pass


# Fournir une session à l'application
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
