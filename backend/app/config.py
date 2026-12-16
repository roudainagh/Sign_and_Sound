import os
from pathlib import Path

from dotenv import load_dotenv

# config.py est dans Sign-Sound/backend/app/ :
# parents[0] = app, parents[1] = backend, parents[2] = Sign-Sound
BACKEND_DIR = Path(__file__).resolve().parents[1]
load_dotenv(BACKEND_DIR / ".env")

ROOT = Path(__file__).resolve().parents[2]
STT_DIR = ROOT / "ml" / "speechtotext"

STT_SRC = STT_DIR / "src" / "models"                      # contient predict.py
STT_MODEL_DIR = os.getenv("STT_MODEL_DIR") or str(STT_DIR / "models" / "asr_best")
STT_NUM_BEAMS = int(os.getenv("STT_NUM_BEAMS", "5"))      # 1 = plus rapide

MAX_UPLOAD_MB = int(os.getenv("MAX_UPLOAD_MB", "20"))
ALLOWED_EXT = {".wav", ".mp3", ".flac", ".ogg", ".webm", ".m4a"}
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")