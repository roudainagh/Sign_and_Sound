"""Transcription audio -> texte avec le modèle Whisper fine-tuné sur DailyTalk.

Usage en ligne de commande :
    python predict.py chemin/vers/audio.wav
    python predict.py audio.wav --model ../../models/asr_best

Usage en Python :
    from predict import ASRPredictor
    asr = ASRPredictor()
    print(asr.predict("audio.wav"))
"""
import argparse
from pathlib import Path

import librosa
import torch
from transformers import pipeline

TARGET_SR = 16_000
DEFAULT_MODEL = Path(__file__).resolve().parents[2] / "models" / "asr_best"


class ASRPredictor:
    def __init__(self, model_dir=DEFAULT_MODEL, device=None, num_beams=5, generate_kwargs=None):
        """num_beams : beam search (comme à l'évaluation). generate_kwargs : ex. {"language": "en", "task": "transcribe"}
        pour un modèle Whisper multilingue. model_dir peut aussi être un nom Hugging Face (ex. "openai/whisper-small.en")."""
        if device is None:
            device = 0 if torch.cuda.is_available() else -1
        # chunk_length_s=30 : les audios plus longs que 30 s sont découpés automatiquement
        self.pipe = pipeline("automatic-speech-recognition", model=str(model_dir), device=device, chunk_length_s=30)
        self.generate_kwargs = {"num_beams": num_beams, **(generate_kwargs or {})}

    def predict(self, audio_path):
        """Retourne la transcription (texte avec casse et ponctuation) d'un fichier audio quelconque."""
        y, _ = librosa.load(str(audio_path), sr=TARGET_SR, mono=True)
        out = self.pipe({"raw": y, "sampling_rate": TARGET_SR}, generate_kwargs=self.generate_kwargs)
        return out["text"].strip()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Transcription audio avec le modèle ASR fine-tuné.")
    parser.add_argument("audio", help="chemin du fichier audio (wav, mp3, flac...)")
    parser.add_argument("--model", default=str(DEFAULT_MODEL), help="dossier du modèle (défaut : models/asr_best)")
    args = parser.parse_args()
    print(ASRPredictor(args.model).predict(args.audio))
