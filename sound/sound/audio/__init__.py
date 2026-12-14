"""Audio processing modules for HearAI Sound."""

from .ast_inference import ASTInference
from .audio_pipeline import AudioFilePipeline
from .streaming_processor import StreamingProcessor
from .config import (
    SAMPLE_RATE,
    WINDOW_SECONDS,
    HOP_SECONDS,
    SAFETY_EVENTS,
    DEFAULT_PREFERENCES,
    PRIORITY_RANK,
    TEMPORAL_WINDOW_SIZE,
    TEMPORAL_MIN_POSITIVE,
    COOLDOWN_SECONDS,
)

__all__ = [
    "ASTInference",
    "AudioFilePipeline",
    "StreamingProcessor",
    "SAMPLE_RATE",
    "WINDOW_SECONDS",
    "HOP_SECONDS",
    "SAFETY_EVENTS",
    "DEFAULT_PREFERENCES",
    "PRIORITY_RANK",
    "TEMPORAL_WINDOW_SIZE",
    "TEMPORAL_MIN_POSITIVE",
    "COOLDOWN_SECONDS",
]
