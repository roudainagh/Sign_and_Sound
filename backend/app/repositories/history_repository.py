"""Repository pour l'historique des analyses."""
from typing import List, Optional
import json

from sqlalchemy.orm import Session

from ..database import AnalysisHistory


class HistoryRepository:
    """Repository pour gérer l'historique des analyses."""

    def __init__(self, db: Session):
        self.db = db

    def create(self, history_data: dict) -> AnalysisHistory:
        """Crée un nouvel enregistrement d'historique."""
        history = AnalysisHistory(
            id=history_data["id"],
            session_id=history_data["session_id"],
            filename=history_data.get("filename"),
            duration_seconds=history_data["duration_seconds"],
            num_windows=history_data["num_windows"],
            detected_events=json.dumps(history_data.get("detected_events", [])),
            alerts_count=history_data.get("alerts_count", 0),
        )
        self.db.add(history)
        self.db.commit()
        self.db.refresh(history)
        return history

    def get_by_id(self, history_id: str) -> Optional[AnalysisHistory]:
        """Récupère un enregistrement par son ID."""
        return self.db.query(AnalysisHistory).filter(AnalysisHistory.id == history_id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> List[AnalysisHistory]:
        """Récupère tout l'historique avec pagination."""
        return (
            self.db.query(AnalysisHistory)
            .order_by(AnalysisHistory.created_at.desc())
            .offset(skip)
            .limit(limit)
            .all()
        )

    def get_by_session(self, session_id: str) -> List[AnalysisHistory]:
        """Récupère l'historique pour une session spécifique."""
        return (
            self.db.query(AnalysisHistory)
            .filter(AnalysisHistory.session_id == session_id)
            .order_by(AnalysisHistory.created_at.desc())
            .all()
        )
