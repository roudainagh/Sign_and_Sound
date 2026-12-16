
import os
import shutil
import subprocess
import tempfile
from pathlib import Path

from app import config
from app.services import asrspeech


class SpeechToTextAgent:
    """
    Agent spécialisé dans la conversion de la parole en texte.

    Entrée : fichier audio sous forme de bytes.
    Sortie : transcription structurée.
    """

    name = "speech_to_text_agent"

    def transcribe(self, audio_data: bytes, filename: str) -> dict:

        # 1. Vérifier que Whisper est disponible
        asr = asrspeech.get_asr()

        if asr is None:
            raise RuntimeError(
                f"Modèle ASR non chargé : {asrspeech.last_error()}"
            )

        # 2. Vérifier le format
        suffix = Path(filename or "").suffix.lower()

        if suffix not in config.ALLOWED_EXT:
            raise ValueError(f"Format non supporté : {suffix}")

        # 3. Vérifier les données audio
        if not audio_data:
            raise ValueError("Fichier audio vide.")

        if len(audio_data) > config.MAX_UPLOAD_MB * 1024 * 1024:
            raise OverflowError(
                f"Fichier trop volumineux (maximum {config.MAX_UPLOAD_MB} Mo)."
            )

        # 4. Vérifier FFmpeg
        ffmpeg_path = shutil.which("ffmpeg")

        if ffmpeg_path is None:
            raise RuntimeError("FFmpeg est introuvable.")

        input_path = None
        output_path = None

        try:
            # 5. Sauvegarder temporairement le fichier reçu
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=suffix
            ) as input_file:
                input_file.write(audio_data)
                input_path = input_file.name

            # 6. Préparer le fichier WAV
            with tempfile.NamedTemporaryFile(
                delete=False,
                suffix=".wav"
            ) as output_file:
                output_path = output_file.name

            # 7. Convertir en WAV 16 kHz mono
            command = [
                ffmpeg_path,
                "-nostdin",
                "-y",
                "-hide_banner",
                "-loglevel", "error",
                "-i", input_path,
                "-vn",
                "-ar", "16000",
                "-ac", "1",
                "-c:a", "pcm_s16le",
                output_path
            ]

            subprocess.run(
                command,
                capture_output=True,
                text=True,
                check=True,
                timeout=120
            )

            # 8. Effectuer la transcription
            transcription = asr.predict(output_path)

            # 9. Retourner un résultat standardisé
            return {
                "agent": self.name,
                "status": "success",
                "task": "speech_to_text",
                "input_type": "audio",
                "output_type": "text",
                "text": transcription
            }

        except subprocess.TimeoutExpired as e:
            raise TimeoutError(
                "La conversion audio a dépassé le délai autorisé."
            ) from e

        except subprocess.CalledProcessError as e:
            raise ValueError(
                f"Impossible de convertir cet audio : {e.stderr[-1000:]}"
            ) from e

        finally:
            # 10. Nettoyer les fichiers temporaires
            for path in (input_path, output_path):
                if path and os.path.exists(path):
                    os.remove(path)


# Instance réutilisable de l'agent
speech_to_text_agent = SpeechToTextAgent()
