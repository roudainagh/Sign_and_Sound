"""Modèles de domaine pour les analyses audio."""
from dataclasses import dataclass, field
from datetime import datetime
from typing import List, Optional


@dataclass
class WindowPrediction:
    """Résultat de prédiction pour une fenêtre audio."""
    window_id: int
    start_sec: float
    end_sec: float
    predicted_class: str
    confidence: float
    top_predictions: List[dict] = field(default_factory=list)
    decision: str = ""
    reason: str = ""


@dataclass
class AudioAnalysisResult:
    """Résultat complet d'une analyse audio."""
    session_id: str
    filename: Optional[str]
    duration_seconds: float
    sample_rate: int
    window_seconds: float
    hop_seconds: float
    num_windows: int
    windows: List[WindowPrediction] = field(default_factory=list)
    alerts: List[dict] = field(default_factory=list)
