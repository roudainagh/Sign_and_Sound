"""Connexion et gestion de la base de données SQLite."""
from __future__ import annotations
import logging
from pathlib import Path
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator

from .models import Base

logger = logging.getLogger(__name__)

# Chemin de la base de données
DATABASE_URL = "sqlite:///./hearai_sound.db"

# Moteur de base de données
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},  # Nécessaire pour SQLite avec multi-threading
    echo=False,
)

# Session factory
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def init_db(db_path: str | Path | None = None) -> None:
    """Initialise la base de données et crée les tables si elles n'existent pas.

    Args:
        db_path: Chemin optionnel pour la base de données (par défaut: ./hearai_sound.db)
    """
    global DATABASE_URL, engine, SessionLocal

    if db_path:
        db_path = Path(db_path)
        db_path.parent.mkdir(parents=True, exist_ok=True)
        DATABASE_URL = f"sqlite:///{db_path}"
        engine = create_engine(
            DATABASE_URL,
            connect_args={"check_same_thread": False},
            echo=False,
        )
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    logger.info(f"Initialisation de la base de données: {DATABASE_URL}")
    Base.metadata.create_all(bind=engine)
    logger.info("Tables créées avec succès")


def get_db() -> Generator[Session, None, None]:
    """Dependency injection pour FastAPI.

    Yields:
        Session SQLAlchemy
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def check_db_connection() -> bool:
    """Vérifie si la connexion à la base de données fonctionne.

    Returns:
        True si la connexion fonctionne, False sinon
    """
    try:
        with engine.connect() as conn:
            conn.execute(text("SELECT 1"))
        return True
    except Exception as e:
        logger.error(f"Erreur de connexion à la base de données: {e}")
        return False
