# HearAI Sound

Application d'assistance auditive basée sur l'IA pour la détection d'événements sonores importants.

## Vue d'ensemble

HearAI Sound est un système intelligent qui aide les personnes ayant des difficultés auditives à identifier les sons importants de leur environnement. Le système utilise un modèle Deep Learning (AST - Audio Spectrogram Transformer) entraîné sur le dataset ESC-50 pour détecter des événements sonores spécifiques.

### Événements surveillés

Les **50 classes ESC-50** sont classées et configurables. Par défaut, **5 événements** déclenchent des alertes :

| Événement | Priorité | Seuil |
|-----------|----------|-------|
| Glass breaking | HIGH | 0.65 |
| Crackling fire | HIGH | 0.60 |
| Clock alarm | MEDIUM | 0.70 |
| Baby crying | MEDIUM | 0.70 |
| Coughing | LOW | 0.70 |

Les 45 autres classes restent détectées (visibles dans les prédictions) mais **mutées par défaut** — réactivables dans la page Paramètres.

## Architecture

Le projet est divisé en trois parties totalement séparées et indépendantes :

1. **SOUND** - Package Python pour l'intelligence artificielle et le traitement audio
   - Modèle AST (Audio Spectrogram Transformer)
   - Pipeline audio avec fenêtrage
   - Sound Agent avec filtrage temporel
   - Système de préférences
   - Installable comme package Python indépendant

2. **BACKEND** - API FastAPI, logique serveur et communication
   - Routes REST et WebSocket
   - Base de données SQLite
   - Intégration avec le package SOUND
   - Gestion des sessions et alertes

3. **FRONTEND** - Interface utilisateur React
   - Dashboard et visualisation
   - Upload et analyse de fichiers audio
   - Écoute en temps réel via WebSocket
   - Gestion des alertes et préférences

```
Utilisateur → React → FastAPI → SOUND Package → AST Model → Sound Agent → FastAPI → React
```

## Structure du projet

```
HearAI_Sound/
├── sound/                      # Package SOUND indépendant
│   ├── sound/
│   │   ├── audio/              # Traitement audio et IA
│   │   │   ├── ast_inference.py
│   │   │   ├── audio_pipeline.py
│   │   │   └── config.py
│   │   ├── agents/             # Logique de décision
│   │   │   ├── agent_core.py
│   │   │   ├── preferences.py
│   │   │   └── temporal_engine.py
│   │   └── models/             # Modèles AST
│   │       └── ast_esc50/
│   │           ├── best_model_state_dict.pth
│   │           ├── esc50_classes.json
│   │           └── preprocessor_config.json
│   ├── setup.py
│   ├── requirements.txt
│   └── README.md
├── backend/                    # API FastAPI
│   ├── app/
│   │   ├── api/                # Routes REST et WebSocket
│   │   │   ├── routes.py
│   │   │   └── websocket_routes.py
│   │   ├── database/           # Modèles et connexion SQLite
│   │   ├── schemas/            # Schémas Pydantic
│   │   ├── services/           # Intégration SOUND
│   │   │   └── sound_service.py
│   │   ├── repositories/       # Accès données
│   │   ├── websocket_manager.py
│   │   └── main.py             # Point d'entrée FastAPI
│   ├── tests/                  # Tests backend
│   ├── requirements.txt
│   └── .env.example
└── frontend/                   # Interface React
    ├── src/
    │   ├── components/         # Composants React
    │   ├── pages/              # Pages de l'application
    │   ├── services/           # Services API
    │   ├── hooks/              # Hooks personnalisés
    │   ├── App.jsx
    │   └── main.jsx
    ├── package.json
    ├── vite.config.js
    └── .env.example
```

## Installation locale

### Prérequis

- Python 3.9+
- Node.js 18+
- npm ou yarn

### SOUND Package

Le package SOUND est installé automatiquement comme dépendance du backend. Si vous souhaitez l'utiliser indépendamment :

```bash
cd sound
pip install -e .
```

### Backend

1. Naviguer vers le dossier backend :
```bash
cd backend
```

2. Créer un environnement virtuel :
```bash
python -m venv venv
source venv/bin/activate  # Sur Windows: venv\Scripts\activate
```

3. Installer les dépendances (inclut le package SOUND) :
```bash
pip install -r requirements.txt
```

4. Configurer les variables d'environnement :
```bash
cp .env.example .env
# Éditer .env si nécessaire
```

5. Démarrer le serveur :
```bash
python -m app.main
```

L'API sera accessible sur `http://localhost:8000`

### Frontend

1. Naviguer vers le dossier frontend :
```bash
cd frontend
```

2. Installer les dépendances :
```bash
npm install
```

3. Configurer les variables d'environnement :
```bash
cp .env.example .env
# Éditer .env si nécessaire
```

4. Démarrer le serveur de développement :
```bash
npm run dev
```

L'application sera accessible sur `http://localhost:3000`

## Utilisation

### Dashboard

Le tableau de bord affiche :
- L'état de connexion au backend
- L'état du modèle IA
- Le nombre d'alertes
- Les alertes récentes

### Analyse Audio

1. Sélectionner un fichier audio (WAV, MP3, OGG, FLAC)
2. Cliquer sur "Lancer l'analyse"
3. Visualiser les résultats :
   - Prédictions par fenêtre
   - Alertes générées
   - Confiances

### Écoute en Direct

La page "Écoute en Direct" (`/live`) capture le microphone via **AudioWorklet**, convertit le flux en PCM16 @ 16 kHz et le transmet au backend par WebSocket (`/ws/audio`). Le backend découpe des fenêtres glissantes de 5 s (pas de 1 s), exécute l'inférence AST hors de la boucle événementielle (`asyncio.to_thread`) et renvoie les prédictions et alertes en temps réel.

### Alertes

La page des alertes affiche toutes les alertes générées avec :
- Niveau de priorité (HIGH, MEDIUM, LOW)
- Confiance de détection
- Date et heure
- Possibilité de marquer comme lu

### Historique

L'historique conserve toutes les analyses avec :
- Nom du fichier
- Durée
- Événements détectés
- Nombre d'alertes

### Paramètres

Les paramètres permettent de :
- Activer/désactiver les notifications
- Définir la priorité minimale
- Désactiver certains événements

## API Endpoints

| Endpoint | Méthode | Description |
|----------|---------|-------------|
| `/` | GET | Vérifier que l'API fonctionne |
| `/health` | GET | État du backend et du modèle |
| `/model/info` | GET | Informations sur le modèle |
| `/api/events` | GET | Événements surveillés |
| `/api/audio/upload` | POST | Analyser un fichier audio |
| `/api/alerts` | GET | Consulter les alertes |
| `/api/alerts/{id}` | GET | Consulter une alerte |
| `/api/alerts/{id}/read` | PATCH | Marquer une alerte comme lue |
| `/api/history` | GET | Consulter l'historique |
| `/api/preferences` | GET | Récupérer les préférences |
| `/api/preferences` | PUT | Modifier les préférences |
| `/api/session/{id}` | DELETE | Réinitialiser une session |

## Tests

### Backend

```bash
cd backend
pytest tests/ -v
```

### Frontend

Les tests frontend nécessitent une configuration supplémentaire avec Jest et React Testing Library.

## Documentation

- `RAPPORT_PROJET.md` — rapport technique complet (architecture, Sound Agent, API, tests, limites)
- `COLAB_INSTRUCTIONS.md` — exécution sur Google Colab

## Google Colab

Pour utiliser ce projet dans Google Colab, voir le fichier `COLAB_INSTRUCTIONS.md`.

## Modèle AST

Le modèle utilisé est AST (Audio Spectrogram Transformer) fine-tuné sur le dataset ESC-50 avec 50 classes.

- **Architecture** : Audio Spectrogram Transformer
- **Base checkpoint** : MIT/ast-finetuned-audioset-10-10-0.4593
- **Nombre de classes** : 50
- **Fréquence d'échantillonnage** : 16 000 Hz
- **Durée des fenêtres** : 5 secondes
- **Décalage entre fenêtres** : 1 seconde

Le modèle a été entraîné et testé sur GPU Tesla T4 dans Google Colab.

## Limitations

- Le modèle AST nécessite une mémoire significative (~329 MB) et une inférence CPU lente (~1-3 s par fenêtre)
- Classification mono-label : une seule classe par fenêtre de 5 s
- Les sessions Google Colab sont temporaires

## Licence

Ce projet est fourni à des fins éducatives et de recherche.

## Remerciements

- Dataset ESC-50 : https://github.com/karolpiczak/ESC-50
- Modèle AST : https://github.com/yizhen201999/AST
