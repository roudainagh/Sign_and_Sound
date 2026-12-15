"""Chargement et inférence du modèle AST fine-tuné sur ESC-50."""
from __future__ import annotations
import json
from pathlib import Path
from typing import Any
import numpy as np

BASE_CHECKPOINT = "MIT/ast-finetuned-audioset-10-10-0.4593"
SAMPLE_RATE = 16_000
CLIP_DURATION = 5.0


def _read_class_names(path: Path) -> list[str]:
    with path.open("r", encoding="utf-8") as f:
        data = json.load(f)
    # Le notebook 02 produit une liste. Le format dictionnaire est aussi accepté
    # pour rester compatible avec certains exports d'expériences.
    if isinstance(data, list):
        names = [str(x) for x in data]
    elif isinstance(data, dict):
        try:
            names = [str(v) for k, v in sorted(data.items(), key=lambda item: int(item[0]))]
        except (TypeError, ValueError):
            raise ValueError("Le JSON des classes doit avoir des clés numériques ordonnables.")
    else:
        raise ValueError("Format non reconnu dans esc50_classes.json.")
    if len(names) != 50 or len(set(names)) != 50:
        raise ValueError("Le fichier des classes doit contenir 50 classes uniques.")
    return names


class ASTInference:
    def __init__(self, model_dir: str | Path, classes_path: str | Path,
                 device: str | None = None, base_checkpoint: str = BASE_CHECKPOINT):
        import torch
        from transformers import ASTFeatureExtractor, ASTForAudioClassification

        self.torch = torch
        self.model_dir = Path(model_dir)
        self.classes_path = Path(classes_path)
        self.weights_path = self.model_dir / "best_model_state_dict.pth"
        for path in (self.model_dir, self.classes_path, self.weights_path):
            if not path.exists():
                raise FileNotFoundError(f"Fichier/dossier AST introuvable : {path}")
        self.classes = _read_class_names(self.classes_path)
        self.device = torch.device(
            device if device else ("cuda" if torch.cuda.is_available() else "cpu")
        )
        if self.device.type == "cuda" and not torch.cuda.is_available():
            raise RuntimeError("CUDA demandé mais aucun GPU CUDA n'est disponible.")

        id2label = {i: name for i, name in enumerate(self.classes)}
        label2id = {name: i for i, name in enumerate(self.classes)}
        self.feature_extractor = ASTFeatureExtractor.from_pretrained(str(self.model_dir))
        self.model = ASTForAudioClassification.from_pretrained(
            base_checkpoint,
            num_labels=len(self.classes),
            id2label=id2label,
            label2id=label2id,
            ignore_mismatched_sizes=True,
        )
        try:
            state_dict = torch.load(self.weights_path, map_location="cpu", weights_only=True)
        except TypeError:
            state_dict = torch.load(self.weights_path, map_location="cpu")
        # Le notebook 02 sauvegarde directement model.state_dict().
        if isinstance(state_dict, dict) and "state_dict" in state_dict:
            state_dict = state_dict["state_dict"]
        self.model.load_state_dict(state_dict, strict=True)
        self.model.to(self.device).eval()
        if int(self.model.config.num_labels) != len(self.classes):
            raise ValueError("Le nombre de sorties AST ne correspond pas aux 50 classes.")

    @staticmethod
    def prepare_waveform(waveform: np.ndarray, sample_rate: int = SAMPLE_RATE) -> np.ndarray:
        if sample_rate != SAMPLE_RATE:
            raise ValueError(f"Rééchantillonne le signal à {SAMPLE_RATE} Hz avant AST.")
        audio = np.asarray(waveform, dtype=np.float32)
        if audio.ndim != 1:
            raise ValueError("AST attend un signal mono (tableau 1D).")
        if audio.size == 0:
            raise ValueError("Le signal audio est vide.")
        if not np.isfinite(audio).all():
            raise ValueError("Le signal contient NaN ou infini.")
        target = int(SAMPLE_RATE * CLIP_DURATION)
        if audio.size < target:
            audio = np.pad(audio, (0, target - audio.size))
        else:
            audio = audio[:target]
        # Normalisation : le micro envoie un signal ~30 dB plus faible qu'un
        # fichier audio. Sans gain, le log-mel est hors distribution et le
        # modèle "hallucine" des classes sur le bruit de fond.
        rms = float(np.sqrt(np.mean(audio.astype(np.float64) ** 2)))
        if rms > 1e-5:
            peak = float(np.max(np.abs(audio)))
            gain = min(0.1 / rms, 0.95 / peak if peak > 0 else 1.0, 30.0)
            if gain > 1.0:
                audio = (audio * np.float32(gain)).astype(np.float32)
        return np.ascontiguousarray(audio, dtype=np.float32)

    def predict_waveform(self, waveform: np.ndarray, sample_rate: int = SAMPLE_RATE,
                         top_k: int = 5) -> dict[str, Any]:
        audio = self.prepare_waveform(waveform, sample_rate)
        encoded = self.feature_extractor(
            audio, sampling_rate=SAMPLE_RATE, return_tensors="pt"
        )
        encoded = {key: value.to(self.device) for key, value in encoded.items()}
        with self.torch.inference_mode():
            logits = self.model(**encoded).logits
            probs = self.torch.softmax(logits, dim=-1)[0].detach().cpu().numpy()
        best = int(np.argmax(probs))
        k = max(1, min(int(top_k), len(self.classes)))
        top = np.argsort(probs)[::-1][:k]
        return {
            "predicted_id": best,
            "predicted_class": self.classes[best],
            "confidence": float(probs[best]),
            "probabilities": probs.astype(np.float32),
            "top_predictions": [
                {"class_name": self.classes[int(i)], "class_id": int(i),
                 "confidence": float(probs[i])} for i in top
            ],
        }

    def predict_file(self, audio_path: str | Path, top_k: int = 5) -> dict[str, Any]:
        import librosa
        audio, _ = librosa.load(str(audio_path), sr=SAMPLE_RATE, mono=True,
                                duration=CLIP_DURATION)
        result = self.predict_waveform(audio, sample_rate=SAMPLE_RATE, top_k=top_k)
        result["audio_file"] = str(audio_path)
        return result
