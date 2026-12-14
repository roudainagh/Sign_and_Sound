# Instructions Google Colab

Ce document explique comment exécuter HearAI Sound dans Google Colab.

## Prérequis

- Un compte Google
- Accès à Google Colab (https://colab.research.google.com/)

## Étape 1 : Monter Google Drive

Exécutez cette cellule pour monter votre Google Drive et stocker le projet de manière persistante :

```python
from google.colab import drive
drive.mount('/content/drive')
```

## Étape 2 : Naviguer vers le dossier du projet

```python
import os
# Remplacez par le chemin réel de votre projet dans Google Drive
os.chdir('/content/drive/MyDrive/HearAI_Sound')
!ls
```

## Étape 3 : Installer les dépendances Python

```python
!pip install fastapi uvicorn[standard] python-multipart sqlalchemy pydantic pydantic-settings torch torchvision transformers librosa soundfile numpy python-dotenv pytest httpx
```

## Étape 4 : Vérifier la disponibilité du GPU

```python
import torch
print(f"GPU disponible: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"Nom du GPU: {torch.cuda.get_device_name(0)}")
```

## Étape 5 : Démarrer le backend FastAPI

Exécutez cette cellule avec `%%bash` et `nohup` pour exécuter le serveur en arrière-plan :

```bash
%%bash
cd /content/drive/MyDrive/HearAI_Sound/backend
nohup python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 > server.log 2>&1 &
echo "Serveur démarré en arrière-plan"
sleep 5
tail -n 20 server.log
```

## Étape 6 : Installer et démarrer le frontend

```bash
%%bash
# Installer Node.js si nécessaire
!curl -fsSL https://deb.nodesource.com/setup_18.x | sudo -E bash -
!sudo apt-get install -y nodejs

cd /content/drive/MyDrive/HearAI_Sound/frontend
npm install
```

Pour le frontend, nous utiliserons ngrok pour créer un tunnel public :

```bash
%%bash
# Installer ngrok
!curl -s https://ngrok-agent.s3.amazonaws.com/ngrok.asc | sudo tee /etc/apt/trusted.gpg.d/ngrok.asc >/dev/null
!echo "deb https://ngrok-agent.s3.amazonaws.com buster main" | sudo tee /etc/apt/sources.list.d/ngrok.list
!sudo apt update && sudo apt install ngrok

# Démarrer le frontend en arrière-plan
cd /content/drive/MyDrive/HearAI_Sound/frontend
nohup npm run dev > frontend.log 2>&1 &
echo "Frontend démarré en arrière-plan"
sleep 5
tail -n 20 frontend.log
```

## Étape 7 : Créer des tunnels publics avec ngrok

```bash
%%bash
# Tunnel pour le backend (port 8000)
ngrok http 8000 &
sleep 3

# Tunnel pour le frontend (port 3000)
ngrok http 3000 &
sleep 3
```

Les URLs publiques seront affichées dans la sortie ngrok. Notez-les pour accéder à l'application.

## Étape 8 : Tester l'API

```python
import requests

# Test health check
response = requests.get('http://localhost:8000/health')
print("Health check:", response.json())

# Test model info
response = requests.get('http://localhost:8000/model/info')
print("Model info:", response.json())
```

## Étape 9 : Arrêter les serveurs

Pour arrêter les serveurs :

```bash
%%bash
# Arrêter les processus
pkill -f uvicorn
pkill -f vite
pkill -f ngrok
echo "Serveurs arrêtés"
```

## Notes importantes

1. **Sessions temporaires** : Google Colab a des sessions temporaires. Après environ 12 heures d'inactivité, la session sera réinitialisée et vous devrez redémarrer les serveurs.

2. **GPU limité** : L'accès au GPU Tesla T4 est gratuit mais peut être limité en fonction de la disponibilité.

3. **Modèle volumineux** : Le modèle AST fait environ 329 MB. Assurez-vous d'avoir suffisamment d'espace dans votre Google Drive.

4. **Tunnel ngrok** : La version gratuite de ngrok génère des URLs temporaires qui changent à chaque redémarrage.

5. **Base de données** : La base de données SQLite sera stockée dans le dossier backend. Elle sera préservée entre les sessions si vous utilisez Google Drive.

## Dépannage

### Le serveur ne démarre pas

Vérifiez les logs :
```bash
cat /content/drive/MyDrive/HearAI_Sound/backend/server.log
```

### Erreur de mémoire GPU

Si vous rencontrez une erreur de mémoire GPU, essayez de libérer la mémoire CUDA :
```python
import torch
torch.cuda.empty_cache()
```

### Problème de connexion au backend depuis le frontend

Assurez-vous que l'URL de l'API dans le frontend (`.env` ou `vite.config.js`) pointe vers l'URL du tunnel ngrok du backend.

## Migration vers un serveur classique

Pour une utilisation en production, envisagez de migrer vers :
- Un VPS (DigitalOcean, Linode, etc.)
- Un service cloud (AWS, GCP, Azure)
- Un service PaaS (Render, Railway, etc.)

L'architecture actuelle est conçue pour être facilement portable.
