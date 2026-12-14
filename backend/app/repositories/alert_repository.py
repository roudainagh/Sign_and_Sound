"""Repository pour les alertes."""
from typing import List, Optional
from datetime import datetime
from sqlalchemy.orm import Session

from ..database import Alert


class AlertRepository:
    """Repository pour gérer les alertes en base de données."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, alert_data: dict) -> Alert:
        """Crée une nouvelle alerte."""
        alert = Alert(
            id=alert_data["id"],
            event=alert_data["event"],
            priority=alert_data["priority"],
            confidence=alert_data["confidence"],
            title=alert_data["title"],
            message=alert_data["message"],
            session_id=alert_data["session_id"],
            audio_timestamp_sec=alert_data["audio_timestamp_sec"],
            timestamp_utc=alert_data["timestamp_utc"],
            is_read=False,
        )
        self.db.add(alert)
        self.db.commit()
        self.db.refresh(alert)
        return alert

    def get_by_id(self, alert_id: str) -> Optional[Alert]:
        """Récupère une alerte par son ID."""
        return self.db.query(Alert).filter(Alert.id == alert_id).first()

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        unread_only: bool = False,
    ) -> List[Alert]:
        """Récupère toutes les alertes avec pagination."""
        query = self.db.query(Alert)
        if unread_only:
            query = query.filter(Alert.is_read == False)
        return query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()

    def mark_as_read(self, alert_id: str) -> Optional[Alert]:
        """Marque une alerte comme lue."""
        alert = self.get_by_id(alert_id)
        if alert:
            alert.is_read = True
            self.db.commit()
            self.db.refresh(alert)
        return alert

    def count_unread(self) -> int:
        """Compte les alertes non lues."""
        return self.db.query(Alert).filter(Alert.is_read == False).count()
