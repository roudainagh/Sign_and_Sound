
import { Loader2, Mic, Square } from "lucide-react";
import { useRef, useState } from "react";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function Recorder() {
  const [isRecording, setIsRecording] = useState(false);
  const [isLoading, setIsLoading] = useState(false);
  const [transcription, setTranscription] = useState("");
  const [error, setError] = useState("");

  const mediaRecorderRef = useRef(null);
  const chunksRef = useRef([]);

  // Démarrer l'enregistrement
  const startRecording = async () => {
    try {
      setError("");
      setTranscription("");

      // Demander l'accès au microphone
      const stream = await navigator.mediaDevices.getUserMedia({
        audio: true,
      });

      // Choisir un format supporté par le navigateur
      const mimeTypes = [
        "audio/webm;codecs=opus",
        "audio/webm",
        "audio/ogg;codecs=opus",
      ];

      const mimeType = mimeTypes.find((type) =>
        MediaRecorder.isTypeSupported(type)
      );

      if (!mimeType) {
        stream.getTracks().forEach((track) => track.stop());
        throw new Error("Format audio non supporté par ce navigateur.");
      }

      const recorder = new MediaRecorder(stream, { mimeType });

      chunksRef.current = [];

      recorder.ondataavailable = (event) => {
        if (event.data.size > 0) {
          chunksRef.current.push(event.data);
        }
      };

      recorder.onstop = async () => {
        // Créer le fichier audio
        const audioBlob = new Blob(chunksRef.current, {
          type: mimeType,
        });

        stream.getTracks().forEach((track) => track.stop());

        // Déterminer l'extension correcte
        const extension = mimeType.includes("ogg") ? "ogg" : "webm";

        const audioFile = new File(
          [audioBlob],
          `recording.${extension}`,
          { type: mimeType }
        );

        // Envoyer l'audio au backend
        await sendAudio(audioFile);
      };

      mediaRecorderRef.current = recorder;
      recorder.start();

      setIsRecording(true);
    } catch (err) {
      setError(err.message || "Impossible d'accéder au microphone.");
    }
  };

  // Arrêter l'enregistrement
  const stopRecording = () => {
    if (
      mediaRecorderRef.current &&
      mediaRecorderRef.current.state === "recording"
    ) {
      mediaRecorderRef.current.stop();
      setIsRecording(false);
    }
  };

  // Envoyer l'audio à FastAPI
  const sendAudio = async (audioFile) => {
    try {
      setIsLoading(true);
      setError("");

      const formData = new FormData();
      formData.append("file", audioFile);

      const response = await fetch(
        `${API_URL}/api/speech/transcribe`,
        {
          method: "POST",
          body: formData,
        }
      );

      const result = await response.json();

      if (!response.ok) {
        throw new Error(result.detail || "Erreur de transcription.");
      }

      setTranscription(result.text);
    } catch (err) {
      setError(err.message || "Erreur lors de l'envoi de l'audio.");
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="recorder">
      <h2>Speech to Text</h2>

      <p>Speak naturally and let HearAI transcribe your voice.</p>

      <button
        onClick={isRecording ? stopRecording : startRecording}
        disabled={isLoading}
      >
        {isRecording ? (
          <>
            <Square size={18} />
            Stop Recording
          </>
        ) : (
          <>
            <Mic size={18} />
            Start Recording
          </>
        )}
      </button>

      {isRecording && (
        <p className="recording-status">
          ● Recording in progress...
        </p>
      )}

      {isLoading && (
        <p>
          <Loader2 size={18} className="spin" />
          Transcribing your audio...
        </p>
      )}

      {error && (
        <p className="error-message">{error}</p>
      )}

      {transcription && (
        <div className="transcription-result">
          <h3>Transcription Result</h3>
          <p>{transcription}</p>
        </div>
      )}
    </div>
  );
}

export default Recorder;
