"""Streaming audio processor: one prepared window -> AST -> Sound Agent.

Reuses ASTInference and SoundAgentCore without reimplementing
preprocessing or temporal logic. Designed for real-time WebSocket
streams where windows arrive already segmented (5 s window, 1 s hop).
"""
from __future__ import annotations
from typing import Optional, Dict, Any

import numpy as np

from ..agents.agent_core import SoundAgentCore
from .config import display_label


class StreamingProcessor:
    """Analyzes individual audio windows for live listening sessions."""

    def __init__(self, ast_model, sound_agent: Optional[SoundAgentCore] = None):
        self.ast = ast_model
        self.agent = sound_agent or SoundAgentCore()

    def process_window(
        self,
        window: np.ndarray,
        session_id: str,
        timestamp_sec: float,
        preferences: Optional[Dict[str, Any]] = None,
        sample_rate: int = 16000,
    ) -> Dict[str, Any]:
        """Process one audio window and return prediction + agent decision.

        Args:
            window: 1D float32 mono waveform (expected ~5 s @ 16 kHz).
            session_id: Session identifier for temporal state isolation.
            timestamp_sec: Start time of the window in seconds (stream clock).
            preferences: Optional user notification preferences.
            sample_rate: Sample rate of the window.

        Returns:
            Dict with prediction fields and agent decision/alert_requests.
        """
        audio = np.asarray(window, dtype=np.float32)
        if audio.ndim != 1 or audio.size == 0 or not np.isfinite(audio).all():
            return {
                "predicted_class": None,
                "predicted_label": None,
                "confidence": 0.0,
                "decision": "NO_ALERT",
                "reason": "invalid_audio_window",
                "alert_requests": [],
            }

        prediction = self.ast.predict_waveform(audio, sample_rate=sample_rate)

        agent_result = self.agent.process_prediction(
            {"event": prediction["predicted_class"],
             "confidence": prediction["confidence"]},
            session_id=session_id,
            timestamp_sec=timestamp_sec,
            preferences=preferences,
        )

        return {
            "predicted_class": prediction["predicted_class"],
            "predicted_label": display_label(prediction["predicted_class"]),
            "confidence": prediction["confidence"],
            "top_predictions": prediction.get("top_predictions", []),
            "decision": agent_result["decision"],
            "reason": agent_result["reason"],
            "alert_requests": agent_result["alert_requests"],
            "suppressed": agent_result.get("suppressed", []),
        }

    def reset_session(self, session_id: str) -> None:
        self.agent.reset_session(session_id)
