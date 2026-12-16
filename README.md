# Sign and Sound

**Sign and Sound** is an AI-powered accessibility platform designed to facilitate communication between deaf or hard-of-hearing people and hearing individuals. It aims to make communication more accessible through intelligent technologies.

The project integrates three main AI modules:

- **Sign-to-Text:** Recognizes sign language gestures and translates them into text.
- **Speech-to-Text:** Converts spoken language into written text using Automatic Speech Recognition (ASR).
- **Sound Detection:** Identifies environmental sounds to provide useful audio awareness.

## Project Structure

```text
Sign_and_Sound/
│
├── ml/
│   ├── signtotext/       # Sign language recognition
│   ├── sounddetection/   # Environmental sound detection
│   └── speechtotext/     # Speech recognition (ASR)
│
├── backend/              # FastAPI backend and AI agents
│
├── frontend/             # React user interface
│
├── .gitignore
└── README.md
```

## Technologies

**Artificial Intelligence & Machine Learning**
- Python
- PyTorch
- Scikit-learn
- MediaPipe
- OpenCV
- Hugging Face Transformers

**Backend & Frontend**
- FastAPI
- React
- Vite

**Experiment Tracking & Model Management**
- MLflow
- DVC

## Key Features

- Speech-to-text transcription.
- Sign language gesture recognition.
- Environmental sound detection.
- Integration of AI modules through a unified application.
- Accessible and user-friendly interface.

## Development

The project is developed collaboratively using Git and GitHub.

- **Main development branch:** `main`
- **Speech-to-Text development branch:** `rania`
- **Sign-to-text development branch:** `roudaina`
- **Sound-to-text development branch:** `nour`

Each module is developed and integrated progressively into the main application.
