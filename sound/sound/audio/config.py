"""Configuration initiale extraite des notebooks HearAI 03 et 07.

Les seuils sont expérimentaux : ils doivent être validés sur un jeu de validation
représentatif avant toute utilisation en situation réelle.
"""

SAMPLE_RATE = 16_000
WINDOW_SECONDS = 5.0
HOP_SECONDS = 1.0

SAFETY_EVENTS = {
    "glass_breaking": {
        "display_name": "Verre brisé",
        "priority": "HIGH",
        "threshold": 0.65,
        "title": "Verre brisé détecté",
        "message": "Un bruit de verre brisé a été détecté.",
    },
    "siren": {
        "display_name": "Sirène",
        "priority": "HIGH",
        "threshold": 0.65,
        "title": "Sirène détectée",
        "message": "Un son de sirène a été détecté.",
    },
    "fireworks": {
        "display_name": "Feu d'artifice",
        "priority": "HIGH",
        "threshold": 0.65,
        "title": "Feu d'artifice détecté",
        "message": "Un son ressemblant à des feux d'artifice a été détecté.",
    },
    "thunderstorm": {
        "display_name": "Orage",
        "priority": "HIGH",
        "threshold": 0.60,
        "title": "Orage détecté",
        "message": "Un orage a été détecté.",
    },
    "car_horn": {
        "display_name": "Klaxon de voiture",
        "priority": "HIGH",
        "threshold": 0.65,
        "title": "Klaxon détecté",
        "message": "Un klaxon de voiture a été détecté.",
    },
    "train": {
        "display_name": "Train",
        "priority": "HIGH",
        "threshold": 0.60,
        "title": "Train détecté",
        "message": "Un train a été détecté à proximité.",
    },
    "chainsaw": {
        "display_name": "Tronçonneuse",
        "priority": "HIGH",
        "threshold": 0.65,
        "title": "Tronçonneuse détectée",
        "message": "Une tronçonneuse a été détectée.",
    },
    "crying_baby": {
        "display_name": "Bébé qui pleure",
        "priority": "MEDIUM",
        "threshold": 0.70,
        "title": "Pleures de bébé détectées",
        "message": "Un son ressemblant à un bébé qui pleure a été détecté.",
    },
    "helicopter": {
        "display_name": "Hélicoptère",
        "priority": "MEDIUM",
        "threshold": 0.65,
        "title": "Hélicoptère détecté",
        "message": "Un hélicoptère a été détecté.",
    },
    "dog": {
        "display_name": "Chien qui aboie",
        "priority": "MEDIUM",
        "threshold": 0.65,
        "title": "Aboiements détectés",
        "message": "Un chien qui aboie a été détecté.",
    },
    "engine": {
        "display_name": "Moteur",
        "priority": "MEDIUM",
        "threshold": 0.65,
        "title": "Moteur détecté",
        "message": "Un moteur a été détecté.",
    },
    "door_wood_creaks": {
        "display_name": "Porte qui grince",
        "priority": "MEDIUM",
        "threshold": 0.70,
        "title": "Grincement de porte détecté",
        "message": "Un grincement de porte a été détecté — quelqu'un pourrait entrer.",
    },
    "footsteps": {
        "display_name": "Pas",
        "priority": "MEDIUM",
        "threshold": 0.65,
        "title": "Pas détectés",
        "message": "Des pas ont été détectés — quelqu'un pourrait approcher.",
    },
    "door_wood_knock": {
        "display_name": "Coup à la porte",
        "priority": "LOW",
        "threshold": 0.75,
        "title": "Coup détecté",
        "message": "Un coup a été détecté.",
    },
    "water_drops": {
        "display_name": "Gouttes d'eau",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Gouttes d'eau détectées",
        "message": "Des gouttes d'eau ont été détectées — fuite possible.",
    },
    "vacuum_cleaner": {
        "display_name": "Aspirateur",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Aspirateur détecté",
        "message": "Un aspirateur a été détecté.",
    },
    "washing_machine": {
        "display_name": "Machine à laver",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Machine à laver détectée",
        "message": "Une machine à laver a été détectée.",
    },
    "toilet_flush": {
        "display_name": "Chasse d'eau",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Chasse d'eau détectée",
        "message": "Une chasse d'eau a été détectée.",
    },
    "rain": {
        "display_name": "Pluie",
        "priority": "LOW",
        "threshold": 0.60,
        "title": "Pluie détectée",
        "message": "De la pluie a été détectée.",
    },
    "crackling_fire": {
        "display_name": "Feu crépitant",
        "priority": "HIGH",
        "threshold": 0.60,
        "title": "Feu détecté",
        "message": "Un feu crépitant a été détecté — risque d'incendie possible.",
    },
    "airplane": {
        "display_name": "Avion",
        "priority": "MEDIUM",
        "threshold": 0.60,
        "title": "Avion détecté",
        "message": "Un avion a été détecté.",
    },
    "clock_alarm": {
        "display_name": "Réveil",
        "priority": "MEDIUM",
        "threshold": 0.70,
        "title": "Alarme détectée",
        "message": "Un réveil a été détecté.",
    },
    "coughing": {
        "display_name": "Toux",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Toux détectée",
        "message": "Une toux a été détectée.",
    },
    "sneezing": {
        "display_name": "Éternuement",
        "priority": "MEDIUM",
        "threshold": 0.70,
        "title": "Éternuement détecté",
        "message": "Un éternuement a été détecté.",
    },
    "cat": {
        "display_name": "Chat",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Chat détecté",
        "message": "Un chat a été détecté.",
    },
    "cow": {
        "display_name": "Vache",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Vache détectée",
        "message": "Une vache a été détectée.",
    },
    "pig": {
        "display_name": "Cochon",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Cochon détecté",
        "message": "Un cochon a été détecté.",
    },
    "sheep": {
        "display_name": "Moutons",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Moutons détectés",
        "message": "Des moutons ont été détectés.",
    },
    "hen": {
        "display_name": "Poule",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Poule détectée",
        "message": "Une poule a été détectée.",
    },
    "rooster": {
        "display_name": "Coq",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Coq détecté",
        "message": "Un coq a été détecté.",
    },
    "frog": {
        "display_name": "Grenouille",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Grenouille détectée",
        "message": "Une grenouille a été détectée.",
    },
    "crow": {
        "display_name": "Corbeau",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Corbeau détecté",
        "message": "Un corbeau a été détecté.",
    },
    "chirping_birds": {
        "display_name": "Oiseaux qui chantent",
        "priority": "LOW",
        "threshold": 0.60,
        "title": "Oiseaux détectés",
        "message": "Des oiseaux qui chantent ont été détectés.",
    },
    "crickets": {
        "display_name": "Grillons",
        "priority": "LOW",
        "threshold": 0.60,
        "title": "Grillons détectés",
        "message": "Des grillons ont été détectés.",
    },
    "insects": {
        "display_name": "Insectes",
        "priority": "LOW",
        "threshold": 0.60,
        "title": "Insectes détectés",
        "message": "Des insectes ont été détectés.",
    },
    "sea_waves": {
        "display_name": "Vagues",
        "priority": "LOW",
        "threshold": 0.60,
        "title": "Vagues détectées",
        "message": "Des vagues ont été détectées.",
    },
    "wind": {
        "display_name": "Vent",
        "priority": "LOW",
        "threshold": 0.60,
        "title": "Vent détecté",
        "message": "Du vent a été détecté.",
    },
    "church_bells": {
        "display_name": "Cloches d'église",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Cloches détectées",
        "message": "Des cloches d'église ont été détectées.",
    },
    "clapping": {
        "display_name": "Applaudissements",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Applaudissements détectés",
        "message": "Des applaudissements ont été détectés.",
    },
    "laughing": {
        "display_name": "Rires",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Rires détectés",
        "message": "Des rires ont été détectés.",
    },
    "breathing": {
        "display_name": "Respiration",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Respiration détectée",
        "message": "Une respiration a été détectée.",
    },
    "snoring": {
        "display_name": "Ronflements",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Ronflements détectés",
        "message": "Des ronflements ont été détectés.",
    },
    "brushing_teeth": {
        "display_name": "Brossage de dents",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Brossage de dents détecté",
        "message": "Un brossage de dents a été détecté.",
    },
    "drinking_sipping": {
        "display_name": "Boire",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Boisson détectée",
        "message": "Un bruit de boisson a été détecté.",
    },
    "pouring_water": {
        "display_name": "Verser de l'eau",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Versement d'eau détecté",
        "message": "Un versement d'eau a été détecté.",
    },
    "can_opening": {
        "display_name": "Ouverture de boîte",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Boîte ouverte détectée",
        "message": "L'ouverture d'une boîte a été détectée.",
    },
    "hand_saw": {
        "display_name": "Scie à main",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Scie à main détectée",
        "message": "Une scie à main a été détectée.",
    },
    "keyboard_typing": {
        "display_name": "Clavier",
        "priority": "LOW",
        "threshold": 0.70,
        "title": "Frappe au clavier détectée",
        "message": "Une frappe au clavier a été détectée.",
    },
    "mouse_click": {
        "display_name": "Clic de souris",
        "priority": "LOW",
        "threshold": 0.75,
        "title": "Clic détecté",
        "message": "Un clic de souris a été détecté.",
    },
    "clock_tick": {
        "display_name": "Tic-tac d'horloge",
        "priority": "LOW",
        "threshold": 0.75,
        "title": "Tic-tac détecté",
        "message": "Le tic-tac d'une horloge a été détecté.",
    },
}


def display_label(class_name: str) -> str:
    """Nom français d'affichage pour une classe ESC-50."""
    cfg = SAFETY_EVENTS.get(class_name)
    if cfg:
        return cfg["display_name"]
    if not class_name:
        return class_name
    return class_name.replace("_", " ").capitalize()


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
