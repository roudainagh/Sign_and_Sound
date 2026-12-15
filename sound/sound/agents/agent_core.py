"""Cœur du Sound Agent, indépendant de FastAPI et de LangGraph."""
from datetime import datetime, timezone
import math

from ..audio.config import SAFETY_EVENTS, DEFAULT_PREFERENCES
from .preferences import is_notification_allowed
from .temporal_engine import TemporalSafetyEngine


class SoundAgentCore:
    def __init__(self, temporal_engine=None):
        self.temporal = temporal_engine or TemporalSafetyEngine()

    def process_prediction(self, prediction, session_id, timestamp_sec,
                           preferences=None):
        if not isinstance(prediction, dict):
            return self._no_alert("invalid_prediction_payload")
        event = prediction.get("event")
        if not isinstance(event, str) or not event:
            return self._no_alert("missing_event")
        try:
            confidence = float(prediction.get("confidence"))
        except (TypeError, ValueError):
            return self._no_alert("invalid_confidence")
        if not math.isfinite(confidence) or not 0 <= confidence <= 1:
            return self._no_alert("invalid_confidence")

        # Une classe ESC-50 non surveillée est une observation négative valide.
        # Une erreur d'inférence, elle, ne doit jamais être envoyée ici.
        temporal = self.temporal.observe_window(
            session_id=session_id,
            predicted_event=event,
            confidence=confidence,
            timestamp_sec=timestamp_sec,
        )

        requests, suppressed = [], []
        for safety_event, result in temporal.items():
            # Alerte immédiate : la classe prédite dépasse le seuil de
            # l'événement et le cooldown est écoulé. Le moteur temporel
            # conserve l'historique pour les statistiques, mais ne
            # conditionne plus le déclenchement.
            if not (result["positive"] and not result["cooldown_active"]):
                continue
            allowed, reason = is_notification_allowed(
                safety_event, preferences or DEFAULT_PREFERENCES
            )
            if not allowed:
                suppressed.append({"event": safety_event, "reason": reason})
                continue
            cfg = SAFETY_EVENTS[safety_event]
            requests.append({
                "type": "safety_event",
                "source": "sound_agent",
                "session_id": session_id,
                "event": safety_event,
                "event_label": cfg["display_name"],
                "confidence": round(float(prediction["confidence"]), 4),
                "priority": cfg["priority"],
                "title": cfg["title"],
                "message": cfg["message"],
                "visual": True,
                "timestamp_utc": datetime.now(timezone.utc).isoformat(),
                "audio_timestamp_sec": float(timestamp_sec),
            })
            # Le cooldown ne démarre qu'après acceptation des préférences.
            self.temporal.commit_alert(session_id, safety_event, timestamp_sec)

        if requests:
            decision, reason = "REQUEST_ALERT", "positive_detection_and_preferences_passed"
        else:
            decision = "NO_ALERT"
            reason = "notification_suppressed" if suppressed else "no_positive_detection"
        return {
            "agent": "sound_agent",
            "decision": decision,
            "reason": reason,
            "alert_requests": requests,
            "suppressed": suppressed,
            "temporal_results": temporal,
        }

    @staticmethod
    def _no_alert(reason):
        return {
            "agent": "sound_agent", "decision": "NO_ALERT", "reason": reason,
            "alert_requests": [], "suppressed": [], "temporal_results": {},
        }

    def reset_session(self, session_id):
        self.temporal.reset_session(session_id)
