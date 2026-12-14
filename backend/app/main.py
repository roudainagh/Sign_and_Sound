"""Application principale FastAPI pour HearAI Sound."""
from __future__ import annotations
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from .api import router
from .api.websocket_routes import router as websocket_router
from .database import init_db
from .services import SoundService

# Configuration du logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Gestion du cycle de vie de l'application FastAPI."""
    logger.info("Démarrage de l'application HearAI Sound...")

    # Initialiser la base de données
    init_db()
    logger.info("Base de données initialisée")

    # Initialiser le Sound Service (charge le modèle AST)
    try:
        SoundService()
        logger.info("Sound Service initialisé avec succès")
    except Exception as e:
        logger.error(f"Erreur lors de l'initialisation du Sound Service: {e}")
        raise

    yield

    logger.info("Arrêt de l'application HearAI Sound...")


# Créer l'application FastAPI
app = FastAPI(
    title="HearAI Sound API",
    description="API pour l'analyse audio et la détection d'événements sonores avec AST",
    version="1.0.0",
    lifespan=lifespan,
)

# Configuration CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # À restreindre en production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inclure les routes API
app.include_router(router)
app.include_router(websocket_router)

# Créer le dossier temp_uploads s'il n'existe pas
Path("temp_uploads").mkdir(exist_ok=True)


@app.on_event("startup")
async def startup_event():
    """Événement de démarrage."""
    logger.info("Application HearAI Sound démarrée")


@app.on_event("shutdown")
async def shutdown_event():
    """Événement d'arrêt."""
    logger.info("Application HearAI Sound arrêtée")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info",
    )
