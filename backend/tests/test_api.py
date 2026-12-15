"""Tests pour l'API HearAI Sound."""
import pytest
from fastapi.testclient import TestClient
from pathlib import Path
import sys

# Ajouter le répertoire parent au path pour les imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.main import app


@pytest.fixture
def client():
    """Fixture pour le client de test FastAPI."""
    return TestClient(app)


def test_root(client):
    """Test de l'endpoint racine."""
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == "HearAI Sound API"
    assert data["status"] == "running"


def test_health_check(client):
    """Test du health check."""
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert "status" in data
    assert "backend" in data


def test_get_model_info(client):
    """Test de récupération des infos modèle."""
    response = client.get("/model/info")
    assert response.status_code == 200
    data = response.json()
    assert "model_type" in data
    assert "num_classes" in data
    assert data["num_classes"] == 50


def test_get_events(client):
    """Test de récupération des événements surveillés."""
    response = client.get("/api/events")
    assert response.status_code == 200
    data = response.json()
    assert "events" in data
    assert len(data["events"]) == 50  # 50 classes ESC-50 configurées


def test_get_preferences(client):
    """Test de récupération des préférences."""
    response = client.get("/api/preferences")
    assert response.status_code == 200
    data = response.json()
    assert "enabled" in data
    assert "minimum_priority" in data
    assert "muted_events" in data


def test_get_alerts_empty(client):
    """Test de récupération des alertes (vide initialement)."""
    response = client.get("/api/alerts")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_get_history_empty(client):
    """Test de récupération de l'historique (vide initialement)."""
    response = client.get("/api/history")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)


def test_upload_invalid_file_type(client):
    """Test d'upload avec un type de fichier invalide."""
    files = {"file": ("test.txt", b"fake content", "text/plain")}
    response = client.post("/api/audio/upload", files=files)
    assert response.status_code == 400


def test_upload_empty_file(client):
    """Test d'upload avec un fichier vide."""
    files = {"file": ("test.wav", b"", "audio/wav")}
    response = client.post("/api/audio/upload", files=files)
    assert response.status_code == 400


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
