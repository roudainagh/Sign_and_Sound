"""HearAI Sound - AI and Audio Processing Package.

This package provides audio processing, AI inference, and decision logic
for sound event detection. It is designed to be used as an independent
library by backend services or other applications.
"""

from .audio.ast_inference import ASTInference
from .audio.audio_pipeline import AudioFilePipeline
from .audio.streaming_processor import StreamingProcessor
from .audio.config import (
    SAMPLE_RATE,
    WINDOW_SECONDS,
    HOP_SECONDS,
    SAFETY_EVENTS,
    DEFAULT_PREFERENCES,
    PRIORITY_RANK,
    TEMPORAL_WINDOW_SIZE,
    TEMPORAL_MIN_POSITIVE,
    COOLDOWN_SECONDS,
    display_label,
)
from .agents.agent_core import SoundAgentCore
from .agents.preferences import normalize_preferences, is_notification_allowed
from .agents.temporal_engine import TemporalSafetyEngine

__version__ = "1.0.0"
__all__ = [
    "ASTInference",
    "AudioFilePipeline",
    "StreamingProcessor",
    "SoundAgentCore",
    "TemporalSafetyEngine",
    "normalize_preferences",
    "is_notification_allowed",
    "SAMPLE_RATE",
    "WINDOW_SECONDS",
    "HOP_SECONDS",
    "SAFETY_EVENTS",
    "DEFAULT_PREFERENCES",
    "PRIORITY_RANK",
    "TEMPORAL_WINDOW_SIZE",
    "TEMPORAL_MIN_POSITIVE",
    "COOLDOWN_SECONDS",
    "display_label",
]
