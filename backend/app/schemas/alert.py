"""Schémas Pydantic pour les alertes et préférences."""
from __future__ import annotations
from typing import Optional, List
from pydantic import BaseModel, Field, validator
from datetime import datetime
from enum import Enum


class PriorityLevel(str, Enum):
    """Niveaux de priorité des alertes."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


class AlertCreate(BaseModel):
    """Schéma pour créer une alerte."""
    event: str = Field(..., description="Nom de l'événement")
    priority: PriorityLevel = Field(..., description="Niveau de priorité")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confiance de la détection")
    title: str = Field(..., description="Titre de l'alerte")
    message: str = Field(..., description="Message descriptif")
    session_id: str = Field(..., description="Identifiant de session")
    audio_timestamp_sec: float = Field(..., ge=0.0, description="Timestamp dans l'audio")


class AlertResponse(BaseModel):
    """Schéma de réponse pour une alerte."""
    id: str = Field(..., description="Identifiant unique de l'alerte")
    event: str = Field(..., description="Nom de l'événement")
    event_label: Optional[str] = Field(None, description="Nom français de l'événement")
    priority: PriorityLevel = Field(..., description="Niveau de priorité")
    confidence: float = Field(..., ge=0.0, le=1.0, description="Confiance de la détection")
    title: str = Field(..., description="Titre de l'alerte")
    message: str = Field(..., description="Message descriptif")
    session_id: str = Field(..., description="Identifiant de session")
    audio_timestamp_sec: float = Field(..., ge=0.0, description="Timestamp dans l'audio")
    timestamp_utc: str = Field(..., description="Timestamp UTC ISO")
    is_read: bool = Field(default=False, description="Statut de lecture")

    class Config:
        from_attributes = True


class AlertUpdate(BaseModel):
    """Schéma pour mettre à jour une alerte."""
    is_read: Optional[bool] = Field(None, description="Nouveau statut de lecture")


class Preferences(BaseModel):
    """Préférences utilisateur pour les notifications."""
    enabled: bool = Field(default=True, description="Notifications activées")
    minimum_priority: PriorityLevel = Field(default=PriorityLevel.LOW, description="Priorité minimale")
    muted_events: List[str] = Field(default_factory=list, description="Événements désactivés")

    @validator("muted_events")
    def validate_muted_events(cls, v):
        """Valide que les événements désactivés sont valides."""
        from ..sound_agent.config import SAFETY_EVENTS
        valid_events = set(SAFETY_EVENTS.keys())
        return [e for e in v if e in valid_events]


class PreferencesResponse(BaseModel):
    """Réponse avec les préférences utilisateur."""
    enabled: bool
    minimum_priority: str
    muted_events: List[str]


class HealthResponse(BaseModel):
    """Réponse du health check."""
    status: str = Field(..., description="Statut du service")
    backend: str = Field(..., description="Statut du backend")
    model_loaded: bool = Field(..., description="Modèle chargé")
    model_device: Optional[str] = Field(None, description="Périphérique du modèle")
    database_connected: bool = Field(..., description="Base de données connectée")
