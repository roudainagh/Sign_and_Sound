"""Repository pour les préférences utilisateur."""
from typing import Optional
import json

from sqlalchemy.orm import Session

from ..database import UserPreferences
from ..modules.sound import DEFAULT_PREFERENCES


class PreferencesRepository:
    """Repository pour gérer les préférences utilisateur."""

    def __init__(self, db: Session):
        self.db = db

    def get(self) -> UserPreferences:
        """Récupère les préférences utilisateur."""
        prefs = self.db.query(UserPreferences).first()
        if not prefs:
            # Créer les préférences par défaut
            prefs = UserPreferences(
                enabled=DEFAULT_PREFERENCES["enabled"],
                minimum_priority=DEFAULT_PREFERENCES["minimum_priority"],
                muted_events=json.dumps(DEFAULT_PREFERENCES["muted_events"]),
            )
            self.db.add(prefs)
            self.db.commit()
            self.db.refresh(prefs)
        return prefs

    def update(self, prefs_data: dict) -> UserPreferences:
        """Met à jour les préférences utilisateur."""
        prefs = self.get()
        prefs.enabled = prefs_data.get("enabled", prefs.enabled)
        prefs.minimum_priority = prefs_data.get("minimum_priority", prefs.minimum_priority)
        prefs.muted_events = json.dumps(prefs_data.get("muted_events", []))
        self.db.commit()
        self.db.refresh(prefs)
        return prefs
