"""Pipeline de fichiers audio : fenêtres 5 s / pas 1 s -> AST -> Sound Agent."""
from __future__ import annotations
from pathlib import Path
import numpy as np
import librosa

from .config import SAMPLE_RATE, WINDOW_SECONDS, HOP_SECONDS, display_label
from ..agents.agent_core import SoundAgentCore


class AudioFilePipeline:
    def __init__(self, ast_model, sound_agent=None,
                 sample_rate=SAMPLE_RATE, window_seconds=WINDOW_SECONDS,
                 hop_seconds=HOP_SECONDS):
        if sample_rate <= 0 or window_seconds <= 0 or hop_seconds <= 0:
            raise ValueError("Les paramètres audio doivent être positifs.")
        if hop_seconds > window_seconds:
            raise ValueError("hop_seconds ne doit pas dépasser window_seconds.")
        self.ast = ast_model
        self.agent = sound_agent or SoundAgentCore()
        self.sample_rate = int(sample_rate)
        self.window_samples = int(round(window_seconds * sample_rate))
        self.hop_samples = int(round(hop_seconds * sample_rate))

    def load_file(self, audio_path: str | Path) -> np.ndarray:
        audio, _ = librosa.load(str(audio_path), sr=self.sample_rate, mono=True)
        if audio.size == 0:
            raise ValueError(f"Fichier audio vide ou illisible : {audio_path}")
        return np.asarray(audio, dtype=np.float32)

    def process_waveform(self, waveform: np.ndarray, session_id: str,
                         preferences=None) -> dict:
        audio = np.asarray(waveform, dtype=np.float32)
        if audio.ndim != 1:
            raise ValueError("Le pipeline attend un signal mono 1D.")
        if audio.size == 0 or not np.isfinite(audio).all():
            raise ValueError("Le signal est vide ou contient des valeurs non finies.")

        # Un audio court forme une fenêtre complétée par des zéros.
        if audio.size <= self.window_samples:
            starts = [0]
        else:
            starts = list(range(
                0,
                audio.size - self.window_samples + 1,
                self.hop_samples
            ))

            # Ajouter une dernière fenêtre pour couvrir la fin du fichier.
            last_start = audio.size - self.window_samples

            if starts[-1] != last_start:
                starts.append(last_start)

        rows, all_alerts = [], []
        for index, start in enumerate(starts):
            window = audio[start:start + self.window_samples]
            if window.size < self.window_samples:
                window = np.pad(window, (0, self.window_samples - window.size))
            start_sec = start / self.sample_rate
            prediction = self.ast.predict_waveform(window, sample_rate=self.sample_rate)
            agent_result = self.agent.process_prediction(
                {"event": prediction["predicted_class"],
                 "confidence": prediction["confidence"]},
                session_id=session_id,
                timestamp_sec=start_sec,
                preferences=preferences,
            )
            alerts = agent_result["alert_requests"]
            all_alerts.extend(alerts)
            rows.append({
                "window_id": index,
                "start_sec": start_sec,
                "end_sec": start_sec + self.window_samples / self.sample_rate,
                "predicted_class": prediction["predicted_class"],
                "predicted_label": display_label(prediction["predicted_class"]),
                "confidence": prediction["confidence"],
                "top_predictions": prediction.get("top_predictions", []),
                "decision": agent_result["decision"],
                "reason": agent_result["reason"],
                "alert_requests": alerts,
            })
        return {
            "session_id": session_id,
            "sample_rate": self.sample_rate,
            "window_seconds": self.window_samples / self.sample_rate,
            "hop_seconds": self.hop_samples / self.sample_rate,
            "num_windows": len(rows),
            "windows": rows,
            "alert_requests": all_alerts,
        }

    def process_file(self, audio_path: str | Path, session_id: str,
                     preferences=None) -> dict:
        audio = self.load_file(audio_path)
        result = self.process_waveform(audio, session_id, preferences)
        result["audio_file"] = str(audio_path)
        result["duration_seconds"] = len(audio) / self.sample_rate
        return result
