"""Schémas Pydantic pour les requêtes et réponses audio."""
from __future__ import annotations
from typing import Optional, List, Any
from pydantic import BaseModel, Field, validator
from datetime import datetime


class TopPrediction(BaseModel):
    """Prédiction top-k du modèle."""
    class_name: str = Field(..., description="Nom de la classe prédite")
    class_id: int = Field(..., description="ID de la classe")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confiance de la prédiction")


class WindowPrediction(BaseModel):
    """Résultat de prédiction pour une fenêtre audio."""
    window_id: int = Field(..., description="ID de la fenêtre")
    start_sec: float = Field(..., ge=0.0, description="Temps de début en secondes")
    end_sec: float = Field(..., ge=0.0, description="Temps de fin en secondes")
    predicted_class: str = Field(..., description="Classe prédite principale")
    predicted_label: Optional[str] = Field(None, description="Nom français de la classe")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confiance de la prédiction")
    top_predictions: List[TopPrediction] = Field(default_factory=list, description="Top-k prédictions")
    decision: str = Field(..., description="Décision du Sound Agent")
    reason: str = Field(..., description="Raison de la décision")


class AudioUploadResponse(BaseModel):
    """Réponse après upload et analyse d'un fichier audio."""
    status: str = Field(..., description="Statut de la réponse")
    session_id: str = Field(..., description="Identifiant de session")
    audio: dict = Field(..., description="Informations sur le fichier audio")
    sample_rate: int = Field(..., description="Fréquence d'échantillonnage")
    window_seconds: float = Field(..., description="Durée des fenêtres en secondes")
    hop_seconds: float = Field(..., description="Décalage entre fenêtres en secondes")
    num_windows: int = Field(..., description="Nombre de fenêtres analysées")
    duration_seconds: float = Field(..., ge=0.0, description="Durée totale de l'audio")
    windows: List[WindowPrediction] = Field(default_factory=list, description="Résultats par fenêtre")
    alerts: List[dict] = Field(default_factory=list, description="Alertes générées")


class AudioAnalysisRequest(BaseModel):
    """Requête pour analyse audio."""
    session_id: Optional[str] = Field(None, description="Identifiant de session optionnel")
    preferences: Optional[dict] = Field(None, description="Préférences utilisateur")


class WaveformData(BaseModel):
    """Données waveform pour analyse en temps réel."""
    data: bytes = Field(..., description="Données audio brutes")
    sample_rate: int = Field(default=16000, ge=8000, le=48000, description="Fréquence d'échantillonnage")
    session_id: Optional[str] = Field(None, description="Identifiant de session")
    preferences: Optional[dict] = Field(None, description="Préférences utilisateur")


class ModelInfo(BaseModel):
    """Informations sur le modèle chargé."""
    model_type: str = Field(..., description="Type de modèle")
    num_classes: int = Field(..., description="Nombre de classes")
    sample_rate: int = Field(..., description="Fréquence d'échantillonnage")
    window_duration: float = Field(..., description="Durée des fenêtres")
    device: str = Field(..., description="Périphérique d'exécution")
    classes: List[str] = Field(..., description="Liste des classes")
