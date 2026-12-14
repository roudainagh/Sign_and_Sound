"""Service d'intégration entre FastAPI et les modules SOUND existants.

Ce service gère le chargement unique du modèle AST, l'initialisation du pipeline
audio et du Sound Agent, et fournit une interface propre pour l'API FastAPI.
"""
from __future__ import annotations
import logging
from pathlib import Path
from typing import Optional, Dict, Any
import uuid

import numpy as np

from sound import (
    ASTInference,
    AudioFilePipeline,
    StreamingProcessor,
    SoundAgentCore,
    normalize_preferences,
)

logger = logging.getLogger(__name__)


class SoundService:
    """Service singleton pour gérer l'inférence audio et le Sound Agent."""

    _instance: Optional[SoundService] = None
    _initialized: bool = False

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(
        self,
        model_dir: Optional[str | Path] = None,
        classes_path: Optional[str | Path] = None,
        device: Optional[str] = None,
    ):
        if self._initialized:
            return

        logger.info("Initialisation du SoundService...")

        # Déterminer les chemins par défaut
        # Models are now in the sound package
        import sound
        sound_dir = Path(sound.__file__).parent
        default_model_dir = sound_dir / "models" / "ast_esc50"

        self.model_dir = Path(model_dir or default_model_dir)
        self.classes_path = self.model_dir / "esc50_classes.json"
        self.device = device

        # Charger le modèle AST
        logger.info(f"Chargement du modèle AST depuis {self.model_dir}...")
        self.ast_model = ASTInference(
            model_dir=self.model_dir,
            classes_path=self.classes_path,
            device=self.device,
        )
        logger.info(f"Modèle AST chargé sur {self.ast_model.device}")

        # Initialiser le Sound Agent
        self.sound_agent = SoundAgentCore()

        # Initialiser le pipeline audio
        self.audio_pipeline = AudioFilePipeline(
            ast_model=self.ast_model,
            sound_agent=self.sound_agent,
        )

        # Initialiser le processeur de streaming pour l'écoute en direct
        self.streaming_processor = StreamingProcessor(
            ast_model=self.ast_model,
            sound_agent=self.sound_agent,
        )

        self._initialized = True
        logger.info("SoundService initialisé avec succès")

    def get_model_info(self) -> Dict[str, Any]:
        """Retourne les informations sur le modèle chargé."""
        return {
            "model_type": "AST (Audio Spectrogram Transformer)",
            "num_classes": len(self.ast_model.classes),
            "sample_rate": 16000,
            "window_duration": 5.0,
            "device": str(self.ast_model.device),
            "classes": self.ast_model.classes,
        }

    def process_audio_file(
        self,
        audio_path: str | Path,
        session_id: Optional[str] = None,
        preferences: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Traite un fichier audio complet et retourne les résultats.

        Args:
            audio_path: Chemin vers le fichier audio
            session_id: Identifiant de session (généré si non fourni)
            preferences: Préférences utilisateur pour les notifications

        Returns:
            Dictionnaire contenant les prédictions et les alertes
        """
        if session_id is None:
            session_id = str(uuid.uuid4())

        logger.info(f"Traitement du fichier audio: {audio_path} (session: {session_id})")

        # Normaliser les préférences
        normalized_prefs = normalize_preferences(preferences)

        try:
            result = self.audio_pipeline.process_file(
                audio_path=audio_path,
                session_id=session_id,
                preferences=normalized_prefs,
            )
            logger.info(f"Traitement terminé: {result['num_windows']} fenêtres analysées")
            return result
        except Exception as e:
            logger.error(f"Erreur lors du traitement audio: {e}")
            raise

    def process_audio_waveform(
        self,
        waveform_data: bytes,
        sample_rate: int = 16000,
        session_id: Optional[str] = None,
        preferences: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Traite des données audio brutes (waveform) depuis un flux.

        Args:
            waveform_data: Données audio brutes (bytes)
            sample_rate: Fréquence d'échantillonnage
            session_id: Identifiant de session
            preferences: Préférences utilisateur

        Returns:
            Dictionnaire contenant les prédictions et les alertes
        """
        import numpy as np
        import io

        if session_id is None:
            session_id = str(uuid.uuid4())

        logger.info(f"Traitement de waveform (session: {session_id})")

        # Normaliser les préférences
        normalized_prefs = normalize_preferences(preferences)

        try:
            # Convertir les bytes en numpy array
            audio_array = np.frombuffer(waveform_data, dtype=np.float32)
            if audio_array.size == 0:
                raise ValueError("Données audio vides")

            result = self.audio_pipeline.process_waveform(
                waveform=audio_array,
                session_id=session_id,
                preferences=normalized_prefs,
            )
            logger.info(f"Traitement waveform terminé: {result['num_windows']} fenêtres")
            return result
        except Exception as e:
            logger.error(f"Erreur lors du traitement waveform: {e}")
            raise

    def process_stream_window(
        self,
        window: "np.ndarray",
        session_id: str,
        timestamp_sec: float,
        sample_rate: int = 16000,
        preferences: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        """Traite une fenêtre audio de streaming (ex: 5 s @ 16 kHz).

        Args:
            window: Fenêtre audio float32 mono 1D
            session_id: Identifiant de session
            timestamp_sec: Timestamp de début de la fenêtre (horloge stream)
            sample_rate: Fréquence d'échantillonnage
            preferences: Préférences utilisateur

        Returns:
            Prédiction + décision du Sound Agent pour cette fenêtre
        """
        normalized_prefs = normalize_preferences(preferences)
        return self.streaming_processor.process_window(
            window=window,
            session_id=session_id,
            timestamp_sec=timestamp_sec,
            preferences=normalized_prefs,
            sample_rate=sample_rate,
        )

    def reset_session(self, session_id: str) -> None:
        """Réinitialise l'état temporel d'une session.

        Args:
            session_id: Identifiant de la session à réinitialiser
        """
        logger.info(f"Réinitialisation de la session: {session_id}")
        self.sound_agent.reset_session(session_id)

    def get_active_sessions(self) -> list[str]:
        """Retourne la liste des sessions actives."""
        return self.sound_agent.temporal.active_sessions()

    @classmethod
    def get_instance(cls) -> SoundService:
        """Retourne l'instance singleton du service."""
        if cls._instance is None:
            raise RuntimeError("SoundService non initialisé. Appelez d'abord __init__")
        return cls._instance

    @classmethod
    def is_initialized(cls) -> bool:
        """Vérifie si le service a été initialisé."""
        return cls._initialized
