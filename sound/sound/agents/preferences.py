from ..audio.config import DEFAULT_PREFERENCES, PRIORITY_RANK, SAFETY_EVENTS


def normalize_preferences(preferences=None):
    prefs = dict(DEFAULT_PREFERENCES)
    if preferences:
        prefs.update(preferences)

    minimum = str(prefs.get("minimum_priority", "LOW")).upper()
    if minimum not in PRIORITY_RANK:
        minimum = "LOW"

    muted = prefs.get("muted_events", [])
    if not isinstance(muted, (list, tuple, set)):
        muted = []

    return {
        "enabled": bool(prefs.get("enabled", True)),
        "minimum_priority": minimum,
        "muted_events": [event for event in muted if event in SAFETY_EVENTS],
    }


def is_notification_allowed(event, preferences=None):
    if event not in SAFETY_EVENTS:
        return False, "unsupported_event"

    prefs = normalize_preferences(preferences)
    priority = SAFETY_EVENTS[event]["priority"]

    if not prefs["enabled"]:
        return False, "notifications_disabled"
    if event in prefs["muted_events"]:
        return False, "event_muted_by_user"
    if PRIORITY_RANK[priority] < PRIORITY_RANK[prefs["minimum_priority"]]:
        return False, "priority_below_user_minimum"
    return True, "allowed"
