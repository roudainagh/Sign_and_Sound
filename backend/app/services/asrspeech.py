import sys

from app import config

# Permet d'importer predict.py, généré par le notebook dans ml/SpeechToText/src/models
sys.path.insert(0, str(config.STT_SRC))

_asr = None
_error = None


def load_model():
    """Charge le modèle une seule fois. Une erreur ici ne doit pas empêcher le serveur de démarrer."""
    global _asr, _error
    try:
        from predict import ASRPredictor   # import ici : pas de crash si predict.py n'existe pas encore
        _asr = ASRPredictor(config.STT_MODEL_DIR, num_beams=config.STT_NUM_BEAMS)
        _error = None
    except Exception as e:
        _asr = None
        _error = f"{type(e).__name__}: {e}"


def get_asr():
    return _asr


def is_loaded() -> bool:
    return _asr is not None


def last_error():
    return _error