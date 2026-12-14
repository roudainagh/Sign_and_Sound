"""Modèles de domaine pour les alertes."""
from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Optional


class PriorityLevel(str, Enum):
    """Niveaux de priorité des alertes."""
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"


@dataclass
class Alert:
    """Modèle de domaine pour une alerte."""
    id: str
    event: str
    priority: PriorityLevel
    confidence: float
    title: str
    message: str
    session_id: str
    audio_timestamp_sec: float
    timestamp_utc: str
    is_read: bool = False

    def mark_as_read(self) -> None:
        """Marque l'alerte comme lue."""
        self.is_read = True
