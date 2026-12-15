"""Routes API FastAPI pour HearAI Sound."""
from __future__ import annotations
import logging
import uuid
import json
from pathlib import Path
from typing import Optional, List
from datetime import datetime

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends, Query
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ..database import get_db, Alert, AnalysisHistory, UserPreferences
from ..schemas import (
    AudioUploadResponse,
    AudioAnalysisRequest,
    ModelInfo,
    AlertResponse,
    AlertUpdate,
    Preferences,
    PreferencesResponse,
    HealthResponse,
    PriorityLevel,
)
from ..services import SoundService
from sound import SAFETY_EVENTS, DEFAULT_PREFERENCES, display_label

logger = logging.getLogger(__name__)

router = APIRouter()

# Taille maximale des fichiers (50 MB)
MAX_FILE_SIZE = 50 * 1024 * 1024

# Formats audio acceptés
ALLOWED_AUDIO_TYPES = [
    "audio/wav",
    "audio/wave",
    "audio/x-wav",
    "audio/mpeg",
    "audio/mp3",
    "audio/ogg",
    "audio/flac",
    "audio/x-flac",
]


@router.get("/", response_model=dict)
async def root():
    """Endpoint racine pour vérifier que l'API fonctionne."""
    return {
        "message": "HearAI Sound API",
        "version": "1.0.0",
        "status": "running",
    }


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Vérifie l'état du backend et du modèle."""
    try:
        from ..database import check_db_connection

        sound_service = SoundService.get_instance()
        model_info = sound_service.get_model_info()

        return HealthResponse(
            status="healthy",
            backend="running",
            model_loaded=True,
            model_device=model_info["device"],
            database_connected=check_db_connection(),
        )
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            backend="running",
            model_loaded=False,
            model_device=None,
            database_connected=False,
        )


@router.get("/model/info", response_model=ModelInfo)
async def get_model_info():
    """Retourne les informations sur le modèle chargé."""
    try:
        sound_service = SoundService.get_instance()
        info = sound_service.get_model_info()
        return ModelInfo(**info)
    except Exception as e:
        logger.error(f"Erreur lors de la récupération des infos modèle: {e}")
        raise HTTPException(status_code=500, detail="Impossible de récupérer les informations du modèle")


@router.post("/api/audio/upload", response_model=AudioUploadResponse)
async def upload_audio(
    file: UploadFile = File(...),
    session_id: Optional[str] = Query(None),
    preferences: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Upload et analyse d'un fichier audio.

    Args:
        file: Fichier audio à analyser
        session_id: Identifiant de session optionnel
        preferences: Préférences utilisateur (JSON string optionnel)
        db: Session de base de données

    Returns:
        Résultats de l'analyse audio
    """
    # Vérifier le type de fichier
    if file.content_type not in ALLOWED_AUDIO_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Type de fichier non supporté. Types acceptés: {', '.join(ALLOWED_AUDIO_TYPES)}"
        )

    # Lire le contenu du fichier
    content = await file.read()

    # Vérifier la taille
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"Fichier trop volumineux. Maximum: {MAX_FILE_SIZE / (1024*1024)} MB"
        )

    if len(content) == 0:
        raise HTTPException(status_code=400, detail="Fichier vide")

    # Parser les préférences si fournies, sinon charger celles de l'utilisateur
    prefs = None
    if preferences:
        try:
            prefs = json.loads(preferences)
        except json.JSONDecodeError:
            raise HTTPException(status_code=400, detail="Préférences JSON invalides")
    else:
        prefs_row = db.query(UserPreferences).first()
        if prefs_row is not None:
            prefs = {
                "enabled": prefs_row.enabled,
                "minimum_priority": prefs_row.minimum_priority,
                "muted_events": (
                    json.loads(prefs_row.muted_events)
                    if prefs_row.muted_events else []
                ),
            }

    # Générer un session_id si non fourni
    if session_id is None:
        session_id = str(uuid.uuid4())

    # Sauvegarder temporairement le fichier
    temp_dir = Path("temp_uploads")
    temp_dir.mkdir(exist_ok=True)
    temp_path = temp_dir / f"{session_id}_{file.filename}"

    try:
        with open(temp_path, "wb") as f:
            f.write(content)

        # Traiter le fichier avec le Sound Service
        sound_service = SoundService.get_instance()
        result = sound_service.process_audio_file(
            audio_path=temp_path,
            session_id=session_id,
            preferences=prefs,
        )

        # Sauvegarder les alertes en base de données
        for alert_req in result.get("alert_requests", []):
            alert = Alert(
                id=str(uuid.uuid4()),
                event=alert_req["event"],
                priority=alert_req["priority"],
                confidence=alert_req["confidence"],
                title=alert_req["title"],
                message=alert_req["message"],
                session_id=session_id,
                audio_timestamp_sec=alert_req["audio_timestamp_sec"],
                timestamp_utc=alert_req["timestamp_utc"],
                is_read=False,
            )
            db.add(alert)

        # Sauvegarder l'historique d'analyse
        detected_events = list(set(
            w["predicted_class"] for w in result.get("windows", [])
        ))
        history = AnalysisHistory(
            id=str(uuid.uuid4()),
            session_id=session_id,
            filename=file.filename,
            duration_seconds=result.get("duration_seconds", 0),
            num_windows=result.get("num_windows", 0),
            detected_events=json.dumps(detected_events),
            alerts_count=len(result.get("alert_requests", [])),
        )
        db.add(history)
        db.commit()

        # Formater la réponse
        return AudioUploadResponse(
            status="success",
            session_id=session_id,
            audio={
                "filename": file.filename,
                "duration_seconds": result.get("duration_seconds", 0),
            },
            sample_rate=result.get("sample_rate", 16000),
            window_seconds=result.get("window_seconds", 5.0),
            hop_seconds=result.get("hop_seconds", 1.0),
            num_windows=result.get("num_windows", 0),
            duration_seconds=result.get("duration_seconds", 0),
            windows=[
                {
                    "window_id": w["window_id"],
                    "start_sec": w["start_sec"],
                    "end_sec": w["end_sec"],
                    "predicted_class": w["predicted_class"],
                    "predicted_label": w.get("predicted_label"),
                    "confidence": w["confidence"],
                    "top_predictions": w.get("top_predictions", []),
                    "decision": w["decision"],
                    "reason": w["reason"],
                }
                for w in result.get("windows", [])
            ],
            alerts=result.get("alert_requests", []),
        )

    except Exception as e:
        logger.error(f"Erreur lors du traitement audio: {e}")
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Erreur lors de l'analyse: {str(e)}")

    finally:
        # Nettoyer le fichier temporaire
        if temp_path.exists():
            temp_path.unlink()


@router.get("/api/alerts", response_model=List[AlertResponse])
async def get_alerts(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    unread_only: bool = Query(False),
    db: Session = Depends(get_db),
):
    """Récupère la liste des alertes.

    Args:
        skip: Nombre d'alertes à sauter (pagination)
        limit: Nombre maximum d'alertes à retourner
        unread_only: Filtrer uniquement les alertes non lues
        db: Session de base de données

    Returns:
        Liste des alertes
    """
    query = db.query(Alert)

    if unread_only:
        query = query.filter(Alert.is_read == False)

    alerts = query.order_by(Alert.created_at.desc()).offset(skip).limit(limit).all()

    return [
        AlertResponse(
            id=alert.id,
            event=alert.event,
            event_label=SAFETY_EVENTS.get(alert.event, {}).get("display_name"),
            priority=PriorityLevel(alert.priority),
            confidence=alert.confidence,
            title=alert.title,
            message=alert.message,
            session_id=alert.session_id,
            audio_timestamp_sec=alert.audio_timestamp_sec,
            timestamp_utc=alert.timestamp_utc,
            is_read=alert.is_read,
        )
        for alert in alerts
    ]


@router.get("/api/alerts/{alert_id}", response_model=AlertResponse)
async def get_alert(alert_id: str, db: Session = Depends(get_db)):
    """Récupère une alerte spécifique.

    Args:
        alert_id: Identifiant de l'alerte
        db: Session de base de données

    Returns:
        Détails de l'alerte
    """
    alert = db.query(Alert).filter(Alert.id == alert_id).first()

    if not alert:
        raise HTTPException(status_code=404, detail="Alerte non trouvée")

    return AlertResponse(
        id=alert.id,
        event=alert.event,
        event_label=SAFETY_EVENTS.get(alert.event, {}).get("display_name"),
        priority=PriorityLevel(alert.priority),
        confidence=alert.confidence,
        title=alert.title,
        message=alert.message,
        session_id=alert.session_id,
        audio_timestamp_sec=alert.audio_timestamp_sec,
        timestamp_utc=alert.timestamp_utc,
        is_read=alert.is_read,
    )


@router.patch("/api/alerts/{alert_id}/read")
async def mark_alert_read(alert_id: str, db: Session = Depends(get_db)):
    """Marque une alerte comme lue.

    Args:
        alert_id: Identifiant de l'alerte
        db: Session de base de données

    Returns:
        Confirmation de la mise à jour
    """
    alert = db.query(Alert).filter(Alert.id == alert_id).first()

    if not alert:
        raise HTTPException(status_code=404, detail="Alerte non trouvée")

    alert.is_read = True
    db.commit()

    return {"status": "success", "message": "Alerte marquée comme lue"}


@router.get("/api/history")
async def get_history(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=1000),
    db: Session = Depends(get_db),
):
    """Récupère l'historique des analyses.

    Args:
        skip: Nombre d'entrées à sauter (pagination)
        limit: Nombre maximum d'entrées à retourner
        db: Session de base de données

    Returns:
        Liste de l'historique des analyses
    """
    history_entries = (
        db.query(AnalysisHistory)
        .order_by(AnalysisHistory.created_at.desc())
        .offset(skip)
        .limit(limit)
        .all()
    )

    return [
        {
            "id": h.id,
            "session_id": h.session_id,
            "filename": h.filename,
            "duration_seconds": h.duration_seconds,
            "num_windows": h.num_windows,
            "detected_events": [
                display_label(e)
                for e in (json.loads(h.detected_events) if h.detected_events else [])
            ],
            "alerts_count": h.alerts_count,
            "created_at": h.created_at.isoformat(),
        }
        for h in history_entries
    ]


@router.get("/api/history/{history_id}")
async def get_history_entry(history_id: str, db: Session = Depends(get_db)):
    """Récupère une entrée d'historique spécifique.

    Args:
        history_id: Identifiant de l'entrée d'historique
        db: Session de base de données

    Returns:
        Détails de l'entrée d'historique
    """
    history = db.query(AnalysisHistory).filter(AnalysisHistory.id == history_id).first()

    if not history:
        raise HTTPException(status_code=404, detail="Entrée d'historique non trouvée")

    return {
        "id": history.id,
        "session_id": history.session_id,
        "filename": history.filename,
        "duration_seconds": history.duration_seconds,
        "num_windows": history.num_windows,
        "detected_events": [
            display_label(e)
            for e in (json.loads(history.detected_events) if history.detected_events else [])
        ],
        "alerts_count": history.alerts_count,
        "created_at": history.created_at.isoformat(),
    }


@router.get("/api/preferences", response_model=PreferencesResponse)
async def get_preferences(db: Session = Depends(get_db)):
    """Récupère les préférences utilisateur.

    Args:
        db: Session de base de données

    Returns:
        Préférences utilisateur actuelles
    """
    prefs = db.query(UserPreferences).first()

    if not prefs:
        # Créer les préférences par défaut
        prefs = UserPreferences(
            enabled=DEFAULT_PREFERENCES["enabled"],
            minimum_priority=DEFAULT_PREFERENCES["minimum_priority"],
            muted_events=json.dumps(DEFAULT_PREFERENCES["muted_events"]),
        )
        db.add(prefs)
        db.commit()
        db.refresh(prefs)

    return PreferencesResponse(
        enabled=prefs.enabled,
        minimum_priority=prefs.minimum_priority,
        muted_events=json.loads(prefs.muted_events) if prefs.muted_events else [],
    )


@router.put("/api/preferences")
async def update_preferences(
    preferences: Preferences,
    db: Session = Depends(get_db),
):
    """Met à jour les préférences utilisateur.

    Args:
        preferences: Nouvelles préférences
        db: Session de base de données

    Returns:
        Préférences mises à jour
    """
    prefs = db.query(UserPreferences).first()

    if not prefs:
        prefs = UserPreferences()
        db.add(prefs)

    prefs.enabled = preferences.enabled
    prefs.minimum_priority = preferences.minimum_priority.value
    prefs.muted_events = json.dumps(preferences.muted_events)
    prefs.updated_at = datetime.utcnow()

    db.commit()
    db.refresh(prefs)

    return PreferencesResponse(
        enabled=prefs.enabled,
        minimum_priority=prefs.minimum_priority,
        muted_events=json.loads(prefs.muted_events) if prefs.muted_events else [],
    )


@router.get("/api/events")
async def get_monitored_events():
    """Retourne la liste des événements surveillés avec leurs configurations."""
    return {
        "events": [
            {
                "name": event_name,
                "display_name": cfg["display_name"],
                "priority": cfg["priority"],
                "threshold": cfg["threshold"],
                "title": cfg["title"],
                "message": cfg["message"],
            }
            for event_name, cfg in SAFETY_EVENTS.items()
        ]
    }


@router.delete("/api/session/{session_id}")
async def reset_session(session_id: str):
    """Réinitialise une session audio.

    Args:
        session_id: Identifiant de la session à réinitialiser

    Returns:
        Confirmation de la réinitialisation
    """
    try:
        sound_service = SoundService.get_instance()
        sound_service.reset_session(session_id)
        return {"status": "success", "message": f"Session {session_id} réinitialisée"}
    except Exception as e:
        logger.error(f"Erreur lors de la réinitialisation de session: {e}")
        raise HTTPException(status_code=500, detail=str(e))
