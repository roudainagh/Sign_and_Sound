
import { useEffect, useState } from "react";
import Recorder from "./components/Recorder";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export default function App() {
  const [backendStatus, setBackendStatus] = useState("Checking...");
  const [error, setError] = useState("");

  useEffect(() => {
    fetch(`${API_URL}/health`)
      .then((response) => {
        if (!response.ok) throw new Error("Backend returned an error");
        return response.json();
      })
      .then((data) =>
        setBackendStatus(data.status === "ok" ? "Connected" : "Unknown")
      )
      .catch(() => {
        setBackendStatus("Unavailable");
        setError("Start the FastAPI backend, then refresh this page.");
      });
  }, []);

  return (
    <main className="page">
      <nav className="nav">
        <div className="brand">
  <img
    src="/signandsound.png"
    alt="Sign & Sound logo"
    style={{
      width: "28px",
      height: "28px",
      objectFit: "contain",
      display: "block",
      flexShrink: 0
    }}
  />
  Sign & Sound
</div>
        <span className="tag">Accessibility assistant</span>
      </nav>

      <section className="hero">
        <p className="eyebrow">WELCOME TO Sign & Sound</p>
        <h1>Communication and awareness, made more accessible.</h1>
        <p className="intro">
          Sign & Sound brings speech captions, sign recognition and environmental
          sound awareness together in one assistant.
        </p>

        {error && <p className="error">{error}</p>}
      </section>

      {/* Speech to Text */}
      <section className="speech-section">
        <Recorder />
      </section>

      {/* Other modules */}
      <section className="modules">
        <article className="module-card">
          <div className="icon">手</div>
          <h2>ASL to Text</h2>
          <p>Recognize selected American Sign Language signs.</p>
          <span className="label">Planned module</span>
        </article>

        <article className="module-card">
          <div className="icon">◉</div>
          <h2>Sound Awareness</h2>
          <p>
            Identify important environmental sounds and safety events.
          </p>
          <span className="label">Planned module</span>
        </article>
      </section>

      <footer>Sign & Sound · Made with care ♡</footer>
    </main>
  );
}
