"""Configuration globale de l'application."""
from pathlib import Path

# Chemins de base
PROJECT_ROOT = Path(__file__).parent.parent.parent.parent
MODELS_DIR = PROJECT_ROOT / "models"
AST_MODEL_DIR = MODELS_DIR / "ast_esc50"

# Configuration API
API_HOST = "0.0.0.0"
API_PORT = 8000
API_TITLE = "HearAI Sound API"
API_VERSION = "1.0.0"

# Configuration Base de données
DATABASE_URL = "sqlite:///./hearai_sound.db"

# Configuration CORS
CORS_ORIGINS = ["*"]  # À restreindre en production

# Configuration Upload
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50 MB
ALLOWED_AUDIO_TYPES = [
    "audio/wav",
    "audio/wave",
    "audio/x-wav",
    "audio/mpeg",
    "audio/mp3",
    "audio/ogg",
    "audio/flac",
    "audio/x-flac",
]

# Dossier temporaire pour les uploads
TEMP_UPLOADS_DIR = PROJECT_ROOT / "backend" / "temp_uploads"
