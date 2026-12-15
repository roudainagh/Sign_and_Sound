"""Tests unitaires des préférences et de la configuration."""
from sound.agents.preferences import normalize_preferences, is_notification_allowed
from sound.audio.config import SAFETY_EVENTS, DEFAULT_PREFERENCES


def test_default_preferences():
    prefs = normalize_preferences(None)
    assert prefs["enabled"] is True
    assert prefs["minimum_priority"] == "LOW"


def test_muted_events_filtered_to_known():
    prefs = normalize_preferences({"muted_events": ["siren", "fake_event"]})
    assert "siren" in prefs["muted_events"]
    assert "fake_event" not in prefs["muted_events"]


def test_minimum_priority_blocks_low():
    prefs = normalize_preferences({"minimum_priority": "HIGH"})
    allowed, reason = is_notification_allowed("coughing", prefs)  # LOW priority, non muté
    assert not allowed
    assert reason == "priority_below_user_minimum"


def test_disabled_blocks_all():
    prefs = normalize_preferences({"enabled": False})
    allowed, _ = is_notification_allowed("siren", prefs)
    assert not allowed


def test_safety_events_structure():
    """Chaque événement a les champs requis."""
    required = {"display_name", "priority", "threshold", "title", "message"}
    for name, cfg in SAFETY_EVENTS.items():
        assert required <= set(cfg), f"{name} manque des champs"
        assert cfg["priority"] in {"LOW", "MEDIUM", "HIGH"}
        assert 0 < cfg["threshold"] <= 1
