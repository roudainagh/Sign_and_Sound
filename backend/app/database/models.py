"""Modèles SQLAlchemy pour la base de données SQLite."""
from __future__ import annotations
from datetime import datetime
from sqlalchemy import Column, String, Float, Boolean, DateTime, Integer, Text
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class Alert(Base):
    """Modèle pour stocker les alertes générées."""
    __tablename__ = "alerts"

    id = Column(String, primary_key=True)
    event = Column(String, nullable=False, index=True)
    priority = Column(String, nullable=False, index=True)
    confidence = Column(Float, nullable=False)
    title = Column(String, nullable=False)
    message = Column(Text, nullable=False)
    session_id = Column(String, nullable=False, index=True)
    audio_timestamp_sec = Column(Float, nullable=False)
    timestamp_utc = Column(String, nullable=False)
    is_read = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class AnalysisHistory(Base):
    """Modèle pour stocker l'historique des analyses audio."""
    __tablename__ = "analysis_history"

    id = Column(String, primary_key=True)
    session_id = Column(String, nullable=False, index=True)
    filename = Column(String, nullable=True)
    duration_seconds = Column(Float, nullable=False)
    num_windows = Column(Integer, nullable=False)
    detected_events = Column(Text, nullable=True)  # JSON string
    alerts_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False)


class UserPreferences(Base):
    """Modèle pour stocker les préférences utilisateur."""
    __tablename__ = "user_preferences"

    id = Column(Integer, primary_key=True, autoincrement=True)
    enabled = Column(Boolean, default=True, nullable=False)
    minimum_priority = Column(String, default="LOW", nullable=False)
    muted_events = Column(Text, nullable=True)  # JSON string
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)
