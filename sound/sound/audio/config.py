"""Configuration initiale extraite des notebooks HearAI 03 et 07.

Les seuils sont expérimentaux : ils doivent être validés sur un jeu de validation
représentatif avant toute utilisation en situation réelle.
"""

SAMPLE_RATE = 16_000
WINDOW_SECONDS = 5.0
HOP_SECONDS = 1.0

SAFETY_EVENTS = {
    "glass_breaking": {
        "display_name": "Glass breaking",
        "priority": "HIGH",
        "threshold": 0.65,
        "title": "Glass breaking detected",
        "message": "A sound resembling breaking glass was detected.",
    },
    "siren": {
        "display_name": "Siren",
        "priority": "HIGH",
        "threshold": 0.65,
        "title": "Siren detected",
        "message": "A siren-like sound was detected.",
    },
    "fireworks": {
        "display_name": "Fireworks",
        "priority": "HIGH",
        "threshold": 0.65,
        "title": "Fireworks detected",
        "message": "A sound resembling fireworks was detected.",
    },
    "thunderstorm": {
        "display_name": "Thunderstorm",
        "priority": "HIGH",
        "threshold": 0.60,
        "title": "Thunderstorm detected",
        "message": "A thunderstorm was detected.",
    },
    "car_horn": {
        "display_name": "Car horn",
        "priority": "HIGH",
        "threshold": 0.65,
        "title": "Car horn detected",
        "message": "A car horn was detected.",
    },
    "train": {
        "display_name": "Train",
        "priority": "HIGH",
        "threshold": 0.60,
        "title": "Train detected",
        "message": "A train was detected nearby.",
    },
    "chainsaw": {
        "display_name": "Chainsaw",
        "priority": "HIGH",
        "threshold": 0.65,
        "title": "Chainsaw detected",
        "message": "A chainsaw was detected.",
    },
    "crying_baby": {
        "display_name": "Baby crying",
        "priority": "MEDIUM",
        "threshold": 0.70,
        "title": "Baby crying detected",
        "message": "A sound resembling a baby crying was detected.",
    },
    "helicopter": {
        "display_name": "Helicopter",
        "priority": "MEDIUM",
        "threshold": 0.65,
        "title": "Helicopter detected",
        "message": "A helicopter was detected.",
    },
    "dog": {
        "display_name": "Dog barking",
        "priority": "MEDIUM",
        "threshold": 0.65,
        "title": "Dog barking detected",
        "message": "A dog barking was detected.",
    },
    "engine": {
        "display_name": "Engine",
        "priority": "MEDIUM",
        "threshold": 0.65,
        "title": "Engine detected",
        "message": "An engine was detected.",
    },
    "door_wood_creaks": {
        "display_name": "Door creaking",
        "priority": "MEDIUM",
        "threshold": 0.70,
        "title": "Door creaking detected",
        "message": "A door creaking was detected — someone may be entering.",
    },
    "footsteps": {
        "display_name": "Footsteps",
        "priority": "MEDIUM",
        "threshold": 0.65,
        "title": "Footsteps detected",
        "message": "Footsteps were detected — someone may be approaching.",
    },
    "door_wood_knock": {
        "display_name": "Door knocking",
        "priority": "LOW",
        "threshold": 0.75,
        "title": "Knocking detected",
        "message": "A knocking sound was detected.",
    },
    "water_drops": {
        "display_name": "Water drops",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Water drops detected",
        "message": "Water drops were detected — a possible leak.",
    },
    "vacuum_cleaner": {
        "display_name": "Vacuum cleaner",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Vacuum cleaner detected",
        "message": "A vacuum cleaner was detected.",
    },
    "washing_machine": {
        "display_name": "Washing machine",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Washing machine detected",
        "message": "A washing machine was detected.",
    },
    "toilet_flush": {
        "display_name": "Toilet flush",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Toilet flush detected",
        "message": "A toilet flush was detected.",
    },
    "rain": {
        "display_name": "Rain",
        "priority": "LOW",
        "threshold": 0.60,
        "title": "Rain detected",
        "message": "Rain was detected.",
    },
}

PRIORITY_RANK = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}
DEFAULT_PREFERENCES = {
    "enabled": True,
    "minimum_priority": "LOW",
    "muted_events": [],
}

TEMPORAL_WINDOW_SIZE = 5
TEMPORAL_MIN_POSITIVE = 3
COOLDOWN_SECONDS = 30.0
