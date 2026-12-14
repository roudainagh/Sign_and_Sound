"""Tests unitaires du moteur temporel (sans modèle AST)."""
import pytest

from sound.agents.temporal_engine import TemporalSafetyEngine
from sound.audio.config import SAFETY_EVENTS, COOLDOWN_SECONDS


@pytest.fixture
def engine():
    return TemporalSafetyEngine(window_size=5, min_positive=3, cooldown_seconds=30.0)


def _observe(engine, session, event, conf, t):
    return engine.observe_window(
        session_id=session,
        predicted_event=event,
        confidence=conf,
        timestamp_sec=t,
    )


def test_alert_after_full_window_with_three_positives(engine):
    """3 positifs sur une fenêtre pleine de 5 déclenchent alert_candidate."""
    # Fenêtre pas encore pleine -> jamais d'alerte
    for t in (0.0, 1.0, 2.0):
        r = _observe(engine, "s1", "siren", 0.8, t)
        assert not r["siren"]["alert_candidate"]
    # 4e observation : historique = 4 < 5 -> toujours pas plein
    r = _observe(engine, "s1", "rain", 0.9, 3.0)
    assert not r["siren"]["alert_candidate"]
    # 5e observation : fenêtre pleine, 4 positifs -> alerte
    r = _observe(engine, "s1", "siren", 0.8, 4.0)
    assert r["siren"]["positive_count"] == 4
    assert r["siren"]["alert_candidate"]


def test_no_alert_below_threshold(engine):
    """Une confiance sous le seuil n'est pas positive."""
    for t in (0.0, 1.0, 2.0, 3.0, 4.0):
        r = _observe(engine, "s1", "siren", 0.50, t)  # seuil siren = 0.65
        assert not r["siren"]["positive"]
        assert not r["siren"]["alert_candidate"]


def test_non_monitored_class_is_negative(engine):
    """Une classe ESC-50 non surveillée compte comme observation négative."""
    r = _observe(engine, "s1", "rain", 0.99, 0.0)
    assert not r["siren"]["positive"]
    assert not r["siren"]["alert_candidate"]


def test_cooldown_blocks_repeat(engine):
    """Après commit_alert, le cooldown bloque une nouvelle alerte."""
    for t in (0.0, 1.0, 2.0, 3.0, 4.0):
        r = _observe(engine, "s1", "siren", 0.9, t)
    assert r["siren"]["alert_candidate"]
    engine.commit_alert("s1", "siren", 4.0)
    # Nouvelles observations dans le cooldown
    for t in (5.0, 6.0, 7.0, 8.0, 9.0):
        r = _observe(engine, "s1", "siren", 0.9, t)
    assert r["siren"]["cooldown_active"]
    assert not r["siren"]["alert_candidate"]
    # Après cooldown (30s)
    for t in (34.0, 35.0, 36.0, 37.0, 38.0):
        r = _observe(engine, "s1", "siren", 0.9, t)
    assert r["siren"]["alert_candidate"]


def test_sessions_are_isolated(engine):
    """Les historiques de deux sessions ne se mélangent pas."""
    for t in range(5):
        _observe(engine, "s1", "siren" if t != 4 else "rain", 0.9, float(t))
        _observe(engine, "s2", "dog" if t != 4 else "rain", 0.9, float(t))
    r1 = _observe(engine, "s1", "siren", 0.9, 5.0)
    r2 = _observe(engine, "s2", "dog", 0.9, 5.0)
    assert r1["siren"]["alert_candidate"]
    assert r2["dog"]["alert_candidate"]


def test_rejects_duplicate_timestamp(engine):
    """Un timestamp non croissant est rejeté."""
    _observe(engine, "s1", "siren", 0.9, 5.0)
    with pytest.raises(ValueError):
        _observe(engine, "s1", "siren", 0.9, 5.0)
