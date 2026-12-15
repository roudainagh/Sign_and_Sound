"""WebSocket routes for real-time audio streaming."""
from __future__ import annotations
import asyncio
import logging
import uuid
from typing import Optional

import numpy as np
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query, Depends
from starlette.websockets import WebSocketDisconnect as WebSocketDisconnected
from sqlalchemy.orm import Session

from ..database import get_db, Alert, UserPreferences
from ..services import SoundService
from ..websocket_manager import manager

logger = logging.getLogger(__name__)

router = APIRouter()

# Streaming parameters (must match sound.audio.config)
TARGET_SAMPLE_RATE = 16000
WINDOW_SECONDS = 5.0
# Hop 5s = fenêtres contigües non chevauchantes (comme l'upload).
# Hop 2s produisait ~2,5 inférences par chunk de 5s -> ~5x de surcharge CPU
# et seule ~20% de la timeline était analysée.
HOP_SECONDS = 5.0
WINDOW_SAMPLES = int(WINDOW_SECONDS * TARGET_SAMPLE_RATE)
HOP_SAMPLES = int(HOP_SECONDS * TARGET_SAMPLE_RATE)
# Keep the buffer bounded: one window plus one hop plus a safety margin
MAX_BUFFER_SAMPLES = WINDOW_SAMPLES + HOP_SAMPLES + TARGET_SAMPLE_RATE


@router.websocket("/ws/audio")
async def websocket_audio_stream(
    websocket: WebSocket,
    session_id: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """WebSocket endpoint for real-time audio streaming.

    Protocol:
    - Client -> Server: binary PCM16 little-endian mono @ 16 kHz, or JSON
      control messages {"type": "START"|"STOP"|"ping"}.
    - Server -> Client: JSON messages
      {"type": "connected"|"analysis_result"|"alert"|"status"|"error", ...}
    """
    if session_id is None:
        session_id = str(uuid.uuid4())

    connection_id = await manager.connect(websocket, session_id)

    try:
        await websocket.send_json({
            "type": "connected",
            "session_id": session_id,
            "connection_id": connection_id,
            "message": "WebSocket connected. Send PCM16 mono @16kHz binary audio.",
        })

        sound_service = SoundService.get_instance()

        # Charger les préférences utilisateur persistées (mutations, priorité min)
        prefs_row = db.query(UserPreferences).first()
        live_preferences = None
        if prefs_row is not None:
            import json as _json
            live_preferences = {
                "enabled": prefs_row.enabled,
                "minimum_priority": prefs_row.minimum_priority,
                "muted_events": (
                    _json.loads(prefs_row.muted_events)
                    if prefs_row.muted_events else []
                ),
            }

        audio_buffer: list[float] = []
        total_samples_received = 0
        listening = True

        while listening:
            message = await websocket.receive()

            if message.get("bytes") is not None:
                data = message["bytes"]
            elif message.get("text") is not None:
                # JSON control message
                try:
                    import json
                    control = json.loads(message["text"])
                except Exception:
                    continue
                msg_type = control.get("type")
                if msg_type == "STOP":
                    listening = False
                    break
                elif msg_type == "ping":
                    await websocket.send_json({"type": "pong"})
                elif msg_type == "START":
                    await websocket.send_json({
                        "type": "status",
                        "state": "LISTENING",
                    })
                continue
            else:
                continue

            # Binary PCM16 -> float32 in [-1, 1]
            audio_pcm16 = np.frombuffer(data, dtype=np.int16)
            if audio_pcm16.size == 0:
                continue
            audio_float32 = audio_pcm16.astype(np.float32) / 32768.0
            audio_buffer.extend(audio_float32.tolist())
            total_samples_received += audio_pcm16.size

            # Process all complete 5s windows, sliding by hop
            while len(audio_buffer) >= WINDOW_SAMPLES:
                # Position réelle de la fenêtre dans le flux :
                # le buffer contient la fin des échantillons reçus.
                # Correct même quand le buffer est tronqué (perte audio).
                window_start = (total_samples_received - len(audio_buffer)) / TARGET_SAMPLE_RATE
                window = np.asarray(audio_buffer[:WINDOW_SAMPLES], dtype=np.float32)
                audio_buffer = audio_buffer[HOP_SAMPLES:]

                # Keep buffer bounded in case processing falls behind
                if len(audio_buffer) > MAX_BUFFER_SAMPLES:
                    audio_buffer = audio_buffer[-MAX_BUFFER_SAMPLES:]

                # Niveau audio RMS pour diagnostic (0 = silence)
                rms = float(np.sqrt(np.mean(window.astype(np.float64) ** 2)))

                # Run inference off the event loop (CPU-heavy)
                try:
                    window_result = await asyncio.to_thread(
                        sound_service.process_stream_window,
                        window,
                        session_id,
                        window_start,
                        TARGET_SAMPLE_RATE,
                        live_preferences,
                    )
                except Exception as e:
                    logger.error(f"Error processing audio window: {e}")
                    await websocket.send_json({
                        "type": "error",
                        "message": f"Error processing audio: {e}",
                    })
                    continue

                logger.info(
                    f"window @{window_start:.1f}s rms={rms:.4f} "
                    f"-> {window_result.get('predicted_class')} "
                    f"{window_result.get('confidence', 0):.2f}"
                )

                await websocket.send_json({
                    "type": "analysis_result",
                    "session_id": session_id,
                    "start_sec": window_start,
                    "end_sec": window_start + WINDOW_SECONDS,
                    "predicted_class": window_result.get("predicted_class"),
                    "predicted_label": window_result.get("predicted_label"),
                    "confidence": window_result.get("confidence", 0.0),
                    "level": round(rms, 4),
                    "top_predictions": window_result.get("top_predictions", []),
                    "decision": window_result.get("decision"),
                    "reason": window_result.get("reason"),
                })

                for alert_req in window_result.get("alert_requests", []):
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
                    db.commit()

                    await websocket.send_json({
                        "type": "alert",
                        "session_id": session_id,
                        "alert": alert_req,
                    })

        await websocket.send_json({"type": "status", "state": "STOPPED"})

    except WebSocketDisconnect:
        logger.info(f"WebSocket disconnected: {connection_id}")
    except WebSocketDisconnected:
        logger.info(f"WebSocket disconnected (starlette): {connection_id}")
    except Exception as e:
        logger.error(f"WebSocket error: {e}", exc_info=True)
        try:
            await websocket.send_json({
                "type": "error",
                "message": str(e),
            })
        except Exception:
            pass
    finally:
        try:
            sound_service.reset_session(session_id)
        except Exception:
            pass
        manager.disconnect(connection_id)
