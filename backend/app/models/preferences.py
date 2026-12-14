"""Modèles de domaine pour les préférences utilisateur."""
from dataclasses import dataclass, field
from typing import List


@dataclass
class UserPreferences:
    """Préférences utilisateur pour les notifications."""
    enabled: bool = True
    minimum_priority: str = "LOW"
    muted_events: List[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        """Convertit en dictionnaire."""
        return {
            "enabled": self.enabled,
            "minimum_priority": self.minimum_priority,
            "muted_events": self.muted_events,
        }

    @classmethod
    def from_dict(cls, data: dict) -> "UserPreferences":
        """Crée depuis un dictionnaire."""
        return cls(
            enabled=data.get("enabled", True),
            minimum_priority=data.get("minimum_priority", "LOW"),
            muted_events=data.get("muted_events", []),
        )
