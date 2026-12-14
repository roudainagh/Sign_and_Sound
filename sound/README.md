# HearAI Sound - AI and Audio Processing Package

A standalone Python package for audio processing and AI-based sound event detection using the Audio Spectrogram Transformer (AST) model.

## Features

- **AST Inference**: Pre-trained AST model fine-tuned on ESC-50 dataset for sound classification
- **Audio Pipeline**: Real-time audio processing with configurable windowing and hop sizes
- **Sound Agent**: Decision logic with temporal filtering to reduce false positives
- **Preferences System**: Configurable notification thresholds and event muting

## Installation

### From source

```bash
git clone https://github.com/yourusername/heari-sound.git
cd hearai-sound/sound
pip install -e .
```

### Dependencies

- Python 3.9+
- PyTorch 2.1.0
- Transformers 4.35.2
- Librosa 0.10.1
- NumPy 1.24.3

## Usage

### Basic Audio Classification

```python
from sound import ASTInference

# Initialize the model
ast = ASTInference(
    model_dir="path/to/models/ast_esc50",
    classes_path="path/to/models/ast_esc50/esc50_classes.json",
    device="cpu"  # or "cuda"
)

# Predict from waveform
result = ast.predict_waveform(audio_waveform, sample_rate=16000)
print(f"Predicted: {result['predicted_class']} (confidence: {result['confidence']:.2f})")
```

### Audio Pipeline with Agent

```python
from sound import ASTInference, AudioFilePipeline, SoundAgentCore

# Initialize components
ast = ASTInference(model_dir="path/to/models", classes_path="path/to/classes.json")
agent = SoundAgentCore()
pipeline = AudioFilePipeline(ast_model=ast, sound_agent=agent)

# Process audio file
result = pipeline.process_file(
    audio_path="audio.wav",
    session_id="session-123",
    preferences={"enabled": True, "minimum_priority": "LOW"}
)

# Get windows and alerts
for window in result["windows"]:
    print(f"{window['start_sec']:.1f}s: {window['predicted_class']} ({window['confidence']:.2f})")

for alert in result["alert_requests"]:
    print(f"ALERT: {alert['title']} - {alert['message']}")
```

### Standalone Agent Usage

```python
from sound import SoundAgentCore, normalize_preferences

agent = SoundAgentCore()

# Process a prediction
result = agent.process_prediction(
    prediction={"event": "glass_breaking", "confidence": 0.85},
    session_id="session-123",
    timestamp_sec=10.5,
    preferences={"enabled": True, "minimum_priority": "MEDIUM"}
)

if result["decision"] == "REQUEST_ALERT":
    print("Alert should be sent!")
    for alert in result["alert_requests"]:
        print(f"  {alert['title']}")
```

## Monitored Events

The package is configured to detect the following safety events:

| Event | Priority | Threshold |
|-------|----------|-----------|
| Glass breaking | HIGH | 0.65 |
| Siren | HIGH | 0.65 |
| Baby crying | MEDIUM | 0.70 |
| Door knocking | LOW | 0.75 |

## Configuration

### Audio Parameters

- `SAMPLE_RATE`: 16000 Hz
- `WINDOW_SECONDS`: 5.0 seconds
- `HOP_SECONDS`: 1.0 second

### Temporal Filtering

- `TEMPORAL_WINDOW_SIZE`: 5 windows
- `TEMPORAL_MIN_POSITIVE`: 3 positive detections
- `COOLDOWN_SECONDS`: 30 seconds between alerts

## API Reference

### ASTInference

Main class for AST model inference.

- `__init__(model_dir, classes_path, device=None, base_checkpoint=...)`
- `predict_waveform(waveform, sample_rate, top_k=5)`
- `predict_file(audio_path, top_k=5)`

### AudioFilePipeline

Pipeline for processing audio files with windowing.

- `__init__(ast_model, sound_agent=None, sample_rate=..., window_seconds=..., hop_seconds=...)`
- `process_file(audio_path, session_id, preferences=None)`
- `process_waveform(waveform, session_id, preferences=None)`

### SoundAgentCore

Decision logic with temporal filtering.

- `__init__(temporal_engine=None)`
- `process_prediction(prediction, session_id, timestamp_sec, preferences=None)`
- `reset_session(session_id)`

### TemporalSafetyEngine

Temporal filtering engine to reduce false positives.

- `__init__(window_size=..., min_positive=..., cooldown_seconds=...)`
- `observe_window(session_id, predicted_event, confidence, timestamp_sec)`
- `commit_alert(session_id, event, timestamp_sec)`
- `reset_session(session_id)`

## License

This package is provided for educational and research purposes.

## Acknowledgments

- Dataset ESC-50: https://github.com/karolpiczak/ESC-50
- Model AST: https://github.com/yizhen201999/AST
