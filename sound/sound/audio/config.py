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
    "crackling_fire": {
        "display_name": "Crackling fire",
        "priority": "HIGH",
        "threshold": 0.60,
        "title": "Fire detected",
        "message": "A crackling fire was detected — possible fire hazard.",
    },
    "airplane": {
        "display_name": "Airplane",
        "priority": "MEDIUM",
        "threshold": 0.60,
        "title": "Airplane detected",
        "message": "An airplane was detected.",
    },
    "clock_alarm": {
        "display_name": "Clock alarm",
        "priority": "MEDIUM",
        "threshold": 0.70,
        "title": "Alarm detected",
        "message": "An alarm clock was detected.",
    },
    "coughing": {
        "display_name": "Coughing",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Coughing detected",
        "message": "Coughing was detected.",
    },
    "sneezing": {
        "display_name": "Sneezing",
        "priority": "MEDIUM",
        "threshold": 0.70,
        "title": "Sneezing detected",
        "message": "Sneezing was detected.",
    },
    "cat": {
        "display_name": "Cat",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Cat detected",
        "message": "A cat was detected.",
    },
    "cow": {
        "display_name": "Cow",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Cow detected",
        "message": "A cow was detected.",
    },
    "pig": {
        "display_name": "Pig",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Pig detected",
        "message": "A pig was detected.",
    },
    "sheep": {
        "display_name": "Sheep",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Sheep detected",
        "message": "Sheep were detected.",
    },
    "hen": {
        "display_name": "Hen",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Hen detected",
        "message": "A hen was detected.",
    },
    "rooster": {
        "display_name": "Rooster",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Rooster detected",
        "message": "A rooster was detected.",
    },
    "frog": {
        "display_name": "Frog",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Frog detected",
        "message": "A frog was detected.",
    },
    "crow": {
        "display_name": "Crow",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Crow detected",
        "message": "A crow was detected.",
    },
    "chirping_birds": {
        "display_name": "Chirping birds",
        "priority": "LOW",
        "threshold": 0.60,
        "title": "Birds detected",
        "message": "Chirping birds were detected.",
    },
    "crickets": {
        "display_name": "Crickets",
        "priority": "LOW",
        "threshold": 0.60,
        "title": "Crickets detected",
        "message": "Crickets were detected.",
    },
    "insects": {
        "display_name": "Insects",
        "priority": "LOW",
        "threshold": 0.60,
        "title": "Insects detected",
        "message": "Insects were detected.",
    },
    "sea_waves": {
        "display_name": "Sea waves",
        "priority": "LOW",
        "threshold": 0.60,
        "title": "Sea waves detected",
        "message": "Sea waves were detected.",
    },
    "wind": {
        "display_name": "Wind",
        "priority": "LOW",
        "threshold": 0.60,
        "title": "Wind detected",
        "message": "Wind was detected.",
    },
    "church_bells": {
        "display_name": "Church bells",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Church bells detected",
        "message": "Church bells were detected.",
    },
    "clapping": {
        "display_name": "Clapping",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Clapping detected",
        "message": "Clapping was detected.",
    },
    "laughing": {
        "display_name": "Laughing",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Laughing detected",
        "message": "Laughing was detected.",
    },
    "breathing": {
        "display_name": "Breathing",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Breathing detected",
        "message": "Breathing was detected.",
    },
    "snoring": {
        "display_name": "Snoring",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Snoring detected",
        "message": "Snoring was detected.",
    },
    "brushing_teeth": {
        "display_name": "Brushing teeth",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Brushing teeth detected",
        "message": "Brushing teeth was detected.",
    },
    "drinking_sipping": {
        "display_name": "Drinking/sipping",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Drinking detected",
        "message": "Drinking or sipping was detected.",
    },
    "pouring_water": {
        "display_name": "Pouring water",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Pouring water detected",
        "message": "Pouring water was detected.",
    },
    "can_opening": {
        "display_name": "Can opening",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Can opening detected",
        "message": "A can being opened was detected.",
    },
    "hand_saw": {
        "display_name": "Hand saw",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Hand saw detected",
        "message": "A hand saw was detected.",
    },
    "keyboard_typing": {
        "display_name": "Keyboard typing",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Keyboard typing detected",
        "message": "Keyboard typing was detected.",
    },
    "mouse_click": {
        "display_name": "Mouse click",
        "priority": "LOW",
        "threshold": 0.75,
        "title": "Mouse click detected",
        "message": "A mouse click was detected.",
    },
    "clock_tick": {
        "display_name": "Clock tick",
        "priority": "LOW",
        "threshold": 0.75,
        "title": "Clock tick detected",
        "message": "A clock ticking was detected.",
    },
}

# Classification des 50 classes ESC-50 par catégorie.
# Utilisée pour le regroupement UI et l'analyse des prédictions.
SOUND_CATEGORIES = {
    "danger": [
        "glass_breaking", "siren", "fireworks", "thunderstorm",
        "car_horn", "train", "chainsaw", "crackling_fire",
    ],
    "human": [
        "crying_baby", "coughing", "sneezing", "laughing",
        "clapping", "breathing", "snoring", "brushing_teeth",
        "drinking_sipping", "keyboard_typing", "mouse_click",
    ],
    "animal": [
        "cat", "cow", "dog", "frog", "hen", "pig", "rooster",
        "sheep", "chirping_birds", "crickets", "crow", "insects",
    ],
    "household": [
        "door_wood_creaks", "door_wood_knock", "footsteps",
        "vacuum_cleaner", "washing_machine", "toilet_flush",
        "pouring_water", "water_drops", "can_opening", "hand_saw",
        "clock_alarm", "clock_tick", "church_bells",
    ],
    "nature": [
        "rain", "sea_waves", "wind", "crickets",
    ],
    "transport": [
        "airplane", "engine", "helicopter", "train",
    ],
}

PRIORITY_RANK = {"LOW": 1, "MEDIUM": 2, "HIGH": 3}

# Événements qui déclenchent des alertes par défaut.
# Les autres classes ESC-50 restent configurées mais mutées par défaut ;
# l'utilisateur peut les réactiver dans les paramètres.
ALERT_EVENTS = {
    "glass_breaking",   # Critique -> HIGH
    "crackling_fire",   # Critique -> HIGH
    "clock_alarm",      # Élevée  -> MEDIUM
    "crying_baby",      # Élevée  -> MEDIUM
    "coughing",         # Moyenne -> LOW
}

DEFAULT_PREFERENCES = {
    "enabled": True,
    "minimum_priority": "LOW",
    "muted_events": sorted(set(SAFETY_EVENTS) - ALERT_EVENTS),
}

TEMPORAL_WINDOW_SIZE = 5
TEMPORAL_MIN_POSITIVE = 3
COOLDOWN_SECONDS = 30.0
