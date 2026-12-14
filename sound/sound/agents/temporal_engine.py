"""Filtrage temporel par session, avec horodatages sur la timeline audio."""
from collections import defaultdict, deque
from threading import RLock
import math

from ..audio.config import (
    SAFETY_EVENTS,
    TEMPORAL_WINDOW_SIZE,
    TEMPORAL_MIN_POSITIVE,
    COOLDOWN_SECONDS,
)


class TemporalSafetyEngine:
    def __init__(self, window_size=TEMPORAL_WINDOW_SIZE,
                 min_positive=TEMPORAL_MIN_POSITIVE,
                 cooldown_seconds=COOLDOWN_SECONDS):
        if window_size < 1 or not 1 <= min_positive <= window_size:
            raise ValueError("Configuration temporelle invalide.")
        if cooldown_seconds < 0:
            raise ValueError("cooldown_seconds doit être >= 0.")

        self.window_size = int(window_size)
        self.min_positive = int(min_positive)
        self.cooldown_seconds = float(cooldown_seconds)
        self.histories = defaultdict(lambda: deque(maxlen=self.window_size))
        self.last_alert_at = {}
        self.last_timestamp = {}
        self._lock = RLock()

    def observe_window(self, session_id, predicted_event, confidence, timestamp_sec):
        if not isinstance(session_id, str) or not session_id.strip():
            raise ValueError("session_id est obligatoire.")
        if not isinstance(predicted_event, str) or not predicted_event:
            raise ValueError("predicted_event doit être une chaîne non vide.")
        try:
            confidence = float(confidence)
            timestamp_sec = float(timestamp_sec)
        except (TypeError, ValueError) as exc:
            raise ValueError("confidence et timestamp_sec doivent être numériques.") from exc
        if not math.isfinite(confidence) or not 0 <= confidence <= 1:
            raise ValueError("confidence doit être comprise entre 0 et 1.")
        if not math.isfinite(timestamp_sec) or timestamp_sec < 0:
            raise ValueError("timestamp_sec doit être positif et fini.")

        with self._lock:
            previous = self.last_timestamp.get(session_id)
            if previous is not None and timestamp_sec <= previous:
                raise ValueError(
                    f"Horodatage audio dupliqué ou désordonné : {timestamp_sec} <= {previous}"
                )
            self.last_timestamp[session_id] = timestamp_sec

            results = {}
            for event, cfg in SAFETY_EVENTS.items():
                key = (session_id, event)
                positive = predicted_event == event and confidence >= cfg["threshold"]
                history = self.histories[key]
                history.append({
                    "positive": bool(positive),
                    "confidence": confidence if positive else None,
                    "timestamp_sec": timestamp_sec,
                })

                positive_entries = [
                    item for item in history if item["positive"]
                ]
                count = len(positive_entries)
                confidences = [
                    item["confidence"] for item in positive_entries
                ]
                full = len(history) == self.window_size
                temporal_pass = full and count >= self.min_positive
                last_alert = self.last_alert_at.get(key)
                cooldown_active = (
                    last_alert is not None
                    and timestamp_sec - last_alert < self.cooldown_seconds
                )
                results[event] = {
                    "positive": bool(positive),
                    "positive_count": int(count),
                    "window_size": self.window_size,
                    "history": [item["positive"] for item in history],
                    "confidences": confidences,
                    "mean_confidence": (
                        sum(confidences) / len(confidences)
                        if confidences else None
                    ),
                    "temporal_pass": bool(temporal_pass),
                    "cooldown_active": bool(cooldown_active),
                    "alert_candidate": bool(temporal_pass and not cooldown_active),
                    "priority": cfg["priority"],
                }
            return results

    def commit_alert(self, session_id, event, timestamp_sec):
        if event not in SAFETY_EVENTS:
            raise ValueError(f"Événement non configuré : {event}")
        timestamp_sec = float(timestamp_sec)
        if not math.isfinite(timestamp_sec) or timestamp_sec < 0:
            raise ValueError("timestamp_sec invalide.")
        with self._lock:
            self.last_alert_at[(session_id, event)] = timestamp_sec

    def reset_session(self, session_id):
        with self._lock:
            for store in (self.histories, self.last_alert_at):
                for key in list(store):
                    if key[0] == session_id:
                        del store[key]
            self.last_timestamp.pop(session_id, None)

    def active_sessions(self):
        return sorted(self.last_timestamp)
