# HearAI Sound — Rapport Technique et Académique

**Projet de fin d'études — Ingénierie en Intelligence Artificielle et Data Science**

| | |
|---|---|
| **Version du document** | 1.0 |
| **Date** | Décembre 2026 |
| **Références code** | Commit Git initial `94ded72` |
| **Périmètre audité** | `sound/`, `backend/`, `frontend/` — état réel du dépôt |

---

## Résumé

HearAI Sound est une application web d'assistance auditive qui détecte en temps réel les événements sonores de l'environnement à l'aide d'un modèle de Deep Learning, l'**AST (Audio Spectrogram Transformer)**, fine-tuné sur le dataset **ESC-50** (2 000 enregistrements, 50 classes). L'architecture repose sur trois composants découplés : un package Python `sound/` qui encapsule l'inférence et la logique de décision, un backend **FastAPI** exposant une API REST et un flux WebSocket binaire, et une interface **React** (Vite + Tailwind CSS) incluant une capture micro via **AudioWorklet**.

La chaîne de traitement complète est : capture PCM16 @ 16 kHz → fenêtres glissantes de 5 s (pas de 1 s) → spectrogramme log-Mel via `ASTFeatureExtractor` → classification softmax 50 classes → **Sound Agent** (moteur temporel 3/5 fenêtres + cooldown 30 s) → filtrage par préférences utilisateur → alertes persistées en SQLite et diffusées au navigateur.

Les 50 classes ESC-50 sont toutes configurées comme événements surveillés, classées en trois niveaux de priorité (HIGH, MEDIUM, LOW) avec seuils de confiance individuels. Les résultats sont vérifiés par tests unitaires du moteur temporel et des préférences, ainsi que par un test de bout en bout WebSocket ayant confirmé une inférence réelle.

**Mots-clés** : reconnaissance d'événements sonores, Audio Spectrogram Transformer, ESC-50, FastAPI, WebSocket, React, accessibilité auditive.

## Abstract

HearAI Sound is a web-based hearing-assistance application that detects environmental sound events in real time using a Deep Learning model — the Audio Spectrogram Transformer (AST) fine-tuned on the ESC-50 dataset (2,000 recordings, 50 classes). The system follows a three-tier architecture: a Python package (`sound/`) encapsulating inference and decision logic, a FastAPI backend exposing REST endpoints and a binary WebSocket stream, and a React frontend with AudioWorklet-based microphone capture.

Audio is captured as PCM16 at 16 kHz, segmented into sliding 5-second windows (1-second hop), converted to log-Mel spectrograms, and classified into 50 sound classes. A "Sound Agent" applies a temporal safety engine (3 positive detections out of 5 windows plus a 30-second cooldown) and user-preference filtering before raising alerts persisted in SQLite and pushed to the browser. All 50 ESC-50 classes are configurable monitored events with per-event confidence thresholds and three priority levels.

## Liste des abréviations

| Sigle | Signification |
|---|---|
| API | Application Programming Interface |
| AST | Audio Spectrogram Transformer |
| CPU / GPU | Central / Graphics Processing Unit |
| ESC-50 | Environmental Sound Classification — 50 classes |
| FFT | Fast Fourier Transform |
| GPU | Graphics Processing Unit (Tesla T4 en Colab) |
| HTTP / REST | HyperText Transfer Protocol / Representational State Transfer |
| JSON | JavaScript Object Notation |
| Mel | Échelle perceptuelle de fréquences |
| PCM | Pulse-Code Modulation |
| Pydantic | Validation de données par typage Python |
| React | Bibliothèque JavaScript de construction d'interfaces |
| SQLAlchemy | ORM Python pour bases de données |
| SQLite | SGBD embarqué fichier |
| VAD | Voice Activity Detection |
| WAV / MP3 / OGG / FLAC | Formats de fichiers audio |
| WebSocket | Protocole de communication bidirectionnelle temps réel |

---

# Table des matières

1. [Introduction générale](#1-introduction-générale)
2. [Présentation générale du projet](#2-présentation-générale-du-projet)
3. [Architecture globale de HearAI](#3-architecture-globale-de-hearai)
4. [Étude détaillée du Sound Agent](#4-étude-détaillée-du-sound-agent)
5. [Développement Backend](#5-développement-backend)
6. [Développement Frontend](#6-développement-frontend)
7. [Intégration et communication](#7-intégration-et-communication)
8. [Tests et évaluation](#8-tests-et-évaluation)
9. [Difficultés rencontrées et solutions apportées](#9-difficultés-rencontrées-et-solutions-apportées)
10. [Limites et perspectives](#10-limites-et-perspectives)
11. [Conclusion générale](#11-conclusion-générale)
12. [Bibliographie et références](#12-bibliographie-et-références)
13. [Annexes](#13-annexes)

---

# 1. Introduction générale

## 1.1 Contexte

Les personnes sourdes et malentendantes font face à une difficulté quotidienne majeure : l'absence ou la dégradation de la perception des sons ambiants. Des événements anodins pour un auditeur — une sonnette, des pas dans un couloir, le grésillement d'une casserole — deviennent des informations inaccessibles. Pire, certains sons signalent des **dangers réels** : sirène d'urgence, verre brisé, aboiements, machine-outil, ou encore des événements domestiques comme la fuite d'eau ou un intrus à la porte. La perte de ces informations impacte directement la sécurité, l'autonomie et la qualité de vie.

## 1.2 Problématique

Comment concevoir un système capable de **percevoir l'environnement sonore en temps réel**, d'**identifier la nature des événements** parmi un large éventail de sons, et de **transmettre cette information sous une forme accessible** (visuelle, textuelle, structurée) à des utilisateurs qui ne peuvent pas compter sur l'audition ?

## 1.3 Solution proposée

HearAI Sound répond à cette problématique par une application web qui combine :

- un **modèle de reconnaissance d'événements sonores** fondé sur l'AST, un Transformer appliqué aux spectrogrammes audio ;
- une **couche de décision métier** (Sound Agent) qui transforme les classifications brutes en alertes pertinentes, en filtrant le bruit et les détections isolées ;
- une **interface web accessible** qui capture le micro en continu, affiche les détections et les alertes en temps réel.

## 1.4 Méthodologie du rapport

Ce document est rédigé à partir d'un **audit exhaustif du code source réel** du dépôt. Chaque affirmation technique est vérifiable dans les fichiers cités en annexes. Lorsque des éléments évoqués dans les spécifications initiales ne sont pas implémentés (agents additionnels, autres modèles, métriques d'entraînement), cela est explicitement signalé — conformément au principe de fidélité à l'implémentation réelle.

---

# 2. Présentation générale du projet

## 2.1 Contexte et problématique utilisateur

Selon l'Organisation mondiale de la santé, plus de 1,5 milliard de personnes dans le monde vivent avec une perte auditive. Pour ces utilisateurs, les applications d'assistance existantes se limitent souvent à l'amplification du son ou à la sous-titrage de la parole. HearAI Sound adopte une approche différente : **la classification automatique d'événements sonores non vocaux**, utile même en l'absence de parole et même pour des sons courts ou ponctuels.

## 2.2 Objectifs

**Objectif général** : fournir à une personne malentendante un canal d'information fiable sur les événements sonores importants de son environnement.

**Objectifs spécifiques atteints dans le code** :

1. Classer tout segment audio de 5 secondes parmi **50 classes** d'événements sonores (couverture ESC-50 complète).
2. Assigner à chaque classe un **niveau de priorité** (HIGH / MEDIUM / LOW) et un seuil de confiance propre.
3. Éviter les alertes parasites grâce à une **règle temporelle** (3 détections positives sur 5 fenêtres consécutives) et un **cooldown** de 30 secondes par événement.
4. Permettre à l'utilisateur de **personnaliser** les notifications (activation globale, priorité minimale, événements mutés).
5. Offrir deux modes d'utilisation : **analyse de fichier** (upload) et **écoute en direct** (streaming micro → WebSocket).
6. Persister les alertes et l'historique dans une base SQLite.

## 2.3 Utilisateurs cibles et cas d'usage

- **Personnes sourdes ou malentendantes** : notification visuelle d'événements (sirène, porte, danger).
- **Aidants et proches** : surveillance d'un domicile via upload de fichiers.
- **Recherche / démonstration** : application dans Google Colab (GPU Tesla T4) avec tunnels ngrok.

**Cas d'usage réels** : un utilisateur lance "Écoute en Direct", le système scanne l'environnement ; une sirène d'ambulance ou un verre brisé produit une alerte rouge après confirmation temporelle ; une pluie ou des oiseaux produisent des détections de faible priorité filtrables dans les paramètres.

## 2.4 Valeur ajoutée de l'IA

La valeur ajoutée est double : (a) le modèle AST capture des **caractéristiques spectro-temporelles** bien supérieures aux approches classiques (MFCC + classifieur) pour des événements courts et variés ; (b) le Sound Agent ajoute une **couche sémantique et temporelle** qui transforme un classifieur probabiliste en système d'alerte utilisable — la classification seule produirait des fausses alertes à chaque fenêtre bruitée.

## 2.5 Limites et contraintes

- Le modèle ne connaît que les **50 classes ESC-50** ; tout son hors vocabulaire est classé dans la classe la plus proche (faux positifs structurels).
- ESC-50 ne contient **pas de vrais sons d'alarmes domestiques** (détecteur de fumée, interphone) — lacune critique pour l'usage réel.
- L'inférence sur CPU est lente (~1-3 s/fenêtre) ; le démarrage du backend prend ~90 s (chargement HuggingFace + poids 330 MB).
- Pas de multi-label : un seul événement est prédit par fenêtre.
- Interface web uniquement (pas d'application mobile native ni de notification système).

---

# 3. Architecture globale de HearAI

## 3.1 Vue d'ensemble réelle

Le projet est organisé en **trois composants strictement séparés** :

```
┌─────────────────────────────────────────────────────────────────┐
│                         UTILISATEUR                              │
│   Navigateur web : http://localhost:3000 (React + Vite)          │
└───────────────┬─────────────────────────────────┬───────────────┘
                │ HTTP REST (axios)               │ WebSocket binaire
                │ JSON / multipart                │ PCM16 @16kHz
                ▼                                 ▼
┌─────────────────────────────────────────────────────────────────┐
│              BACKEND FastAPI — http://localhost:8000              │
│  app/api/routes.py        app/api/websocket_routes.py           │
│  app/services/sound_service.py (singleton)                      │
│  app/database/  SQLite (alerts, analysis_history, preferences)  │
│  app/repositories/  (implémentés mais non utilisés)             │
└───────────────┬─────────────────────────────────────────────────┘
                │ import Python : from sound import ...
                ▼
┌─────────────────────────────────────────────────────────────────┐
│        PACKAGE SOUND — sound/ (installable via pip -e)          │
│  sound/audio/ast_inference.py      AST + ESC-50 (50 classes)    │
│  sound/audio/audio_pipeline.py     fichiers : fenêtres 5s/1s    │
│  sound/audio/streaming_processor.py streaming : 1 fenêtre       │
│  sound/audio/config.py             SAFETY_EVENTS (50), seuils   │
│  sound/agents/agent_core.py        SoundAgentCore               │
│  sound/agents/temporal_engine.py   TemporalSafetyEngine         │
│  sound/agents/preferences.py       filtrage notifications       │
│  sound/models/ast_esc50/           best_model_state_dict.pth     │
│                                    (~330 MB, hors Git)           │
└─────────────────────────────────────────────────────────────────┘
```

## 3.2 Agents : prévus vs implémentés

La vision initiale du projet envisageait une **architecture multi-agents** :

| Agent | Prévu | Implémenté | Statut |
|---|---|---|---|
| Supervisor Agent | Orchestration multi-agents | — | ❌ Non implémenté |
| **Sound Agent** | Classification + décision alerte | `SoundAgentCore` + `TemporalSafetyEngine` | ✅ Fonctionnel |
| Sign Agent | Reconnaissance gestuelle / langue des signes | — | ❌ Non implémenté |
| Conversation Agent | Dialogue vocal sous-titré | — | ❌ Non implémenté |
| Personalization Agent | Adaptation long terme | `preferences.py` (version simple : enabled/minimum_priority/muted_events) | ⚠️ Partiel |
| Knowledge Retrieval Agent | Base de connaissances | — | ❌ Non implémenté |

**Conclusion d'audit** : seul le Sound Agent existe. Le module `personalization` se limite à des préférences statiques persistées en base — il n'y a ni orchestration, ni LangGraph, ni agent de supervision. Le docstring de `agent_core.py` mentionne explicitement "indépendant de FastAPI et de LangGraph" : l'abstraction est préparée mais non exploitée.

## 3.3 Rôle des composants

**Package `sound/`** — bibliothèque Python indépendante, installable (`setup.py`, `pip install -e ../sound`). Contient toute la logique IA et décisionnelle : chargement du modèle, prétraitement, fenêtrage, inférence, filtrage temporel, préférences. Ne dépend d'aucun framework web — c'est la brique réutilisable.

**Backend `backend/`** — API FastAPI. Responsabilités : servir les routes REST, gérer le flux WebSocket, persister alertes/historique/préférences en SQLite, et instancier le `SoundService` singleton qui charge le modèle une seule fois au démarrage (lifespan).

**Frontend `frontend/`** — SPA React. Responsabilités : UI, capture micro via WebSocket, affichage des prédictions/alertes, formulaires de préférences, upload de fichiers. Ne contient **aucune logique IA** — tout est délégué au backend.

## 3.4 Flux de données

**Mode fichier** : `UploadFile` → validation MIME/taille → écriture temporaire → `librosa.load` (16 kHz, mono) → fenêtres 5 s/1 s → AST → agent → réponse JSON agrégée + INSERT alertes/historique.

**Mode live** : `getUserMedia` → `AudioWorklet` (Float32) → rééchantillonnage linéaire → PCM16 → trames binaires WebSocket → buffer serveur → fenêtre 5 s → `asyncio.to_thread` (inférence hors event-loop) → `analysis_result` + éventuel `alert` JSON.

---

# 4. Étude détaillée du Sound Agent

## 4.1 Objectif

Le Sound Agent est le cœur décisionnel du système. Il reçoit les sorties brutes du modèle AST (classe + confiance par fenêtre) et répond à une question : **"cet événement mérite-t-il une notification utilisateur ?"** Il remplit trois fonctions : agrégation temporelle (un événement réel persiste sur plusieurs fenêtres), filtrage anti-spam (cooldown), et respect des préférences.

## 4.2 Dataset ESC-50

**ESC-50** (Piczak, 2015) est un dataset de référence pour la classification d'événements sonores environnementaux :

- **2 000 clips audio**, 5 secondes chacun, 44.1 kHz, mono, format .wav ;
- **50 classes** organisées en **5 catégories** : animaux (13 classes : chien, chat, vache, coq, grenouille, corbeau, oiseaux...), sons de la nature et de l'eau (pluie, vagues, vent, grillons, insectes, tempête), sons humains non vocaux (bébé qui pleure, toux, éternuement, rire, applaudissements, respiration, ronflement, brossage de dents, boisson, frappe clavier, clic souris), sons intérieurs/domestiques (coup à la porte, porte qui grince, pas, aspirateur, machine à laver, chasse d'eau, gouttes d'eau, ouverture de boîte, scie, carillon d'église, alarme), et sons extérieurs/urbains (avion, moteur, hélicoptère, train, klaxon, sirène, feux d'artifice, tonnerre, verre brisé, tronçonneuse, feu de bois).
- Répartition : **40 extraits par classe**, enregistrés à partir de sources libres (Freesound, BBC Sound Effects).

**Utilisation dans HearAI** : le dataset a servi à **fine-tuner** le modèle AST (voir §4.5). Les 50 noms de classes sont exportés dans `sound/sound/models/ast_esc50/esc50_classes.json` (liste triée alphabétiquement) et servent de vocabulaire de sortie. Le fichier `config.py` documente que la configuration "est extraite des notebooks HearAI 03 et 07" — **ces notebooks ne sont pas présents dans le dépôt** (voir §9 et §10).

**Limites du dataset** : clips de 5 s exactement (coïncide avec la fenêtre d'analyse), enregistrements de studio propres (décalage avec le bruit réel d'une maison), absence de classes d'alarme domestique, et une seule classe par clip (pas de sons simultanés).

## 4.3 Préparation des données audio

### En entraînement (hors dépôt)

Le code d'entraînement n'est **pas versionné**. On sait seulement, via les artefacts, que : les spectrogrammes sont produits par `ASTFeatureExtractor` avec `num_mel_bins=128`, `sampling_rate=16000`, normalisation `mean=-4.2677`, `std=4.5690`, padding/troncature à `max_length=1024` images. Le checkpoint de base est `MIT/ast-finetuned-audioset-10-10-0.4593` (AST pré-entraîné sur AudioSet, mAP 0,4593).

### En inférence (dans le code)

| Étape | Implémentation | Fichier |
|---|---|---|
| Capture | PCM16 @16 kHz depuis le navigateur | `frontend/src/services/liveAudioService.js` |
| Rééchantillonnage | Interpolation linéaire 44.1/48 kHz → 16 kHz | `liveAudioService.js::resample` |
| Fenêtrage | 5 s / hop 1 s, buffer glissant serveur | `backend/app/api/websocket_routes.py` |
| Padding/troncature | À exactement 80 000 échantillons (5 s × 16 kHz) | `ast_inference.py::prepare_waveform` |
| Validation | 1D, fini, non vide | `prepare_waveform`, `streaming_processor.py` |
| Spectrogramme | `ASTFeatureExtractor` → tenseur normalisé | `ast_inference.py::predict_waveform` |
| Décodage fichier | `librosa.load(sr=16000, mono=True)` | `audio_pipeline.py::load_file` |

**Choix notables** : le rééchantillonnage côté client est une **interpolation linéaire** — simple mais sans filtrage anti-repliement (aliasing possible au-dessus de 8 kHz). Aucune normalisation de gain, aucun VAD, aucune réduction de bruit : le modèle reçoit le signal brut.

## 4.4 Modèles de Deep Learning

### 4.4.1 AST — Audio Spectrogram Transformer

**Principe** : AST (Gong et al., 2021, "AST: Audio Spectrogram Transformer", arXiv:2104.01778) applique l'architecture **Vision Transformer** aux spectrogrammes audio. Le signal est converti en spectrogramme log-Mel, découpé en patches, projeté en embeddings, enrichi d'embeddings positionnels, puis traité par des blocs Transformer (attention multi-têtes + MLP) avec une tête de classification.

**Architecture utilisée** (`transformers.ASTForAudioClassification`, checkpoint `MIT/ast-finetuned-audioset-10-10-0.4593`) :

- extracteur : 128 bandes Mel, ~1024 images temporelles pour 5 s @ 16 kHz ;
- patch embedding + positional embedding ;
- encodeur Transformer (12 couches pour la variante base) ;
- tête de classification à **50 sorties** (re-initialisée car le checkpoint AudioSet en a 527 — `ignore_mismatched_sizes=True` puis `load_state_dict(strict=True)` sur les poids fine-tunés ESC-50).

**Chargement** (`ast_inference.py`) : le modèle de base est téléchargé depuis HuggingFace, le classifieur est ré-initialisé à 50 labels (`id2label`/`label2id`), puis les poids fine-tunés `best_model_state_dict.pth` (~330 MB) sont chargés avec `strict=True` — toute divergence de structure lève une erreur. Le modèle passe en `eval()` + `inference_mode()` (pas de dropout, pas de gradients).

**Fonction de perte / optimiseur / hyperparamètres d'entraînement** : **non vérifiables** — le code d'entraînement n'est pas dans le dépôt. On ne peut affirmer ni CrossEntropy, ni AdamW, ni le nombre d'époques.

### 4.4.2 CNN et YAMNet — ABSENTS du dépôt

Le cahier des charges mentionne un CNN entraîné sur ESC-50 (val. 67 %, test ~58,75 %) et YAMNet (97,5 % sur 4 classes). **Aucun de ces deux modèles n'existe dans le code actuel** : ni fichier, ni import, ni référence. Ces chiffres proviennent vraisemblablement d'expériences antérieures (notebooks non versionnés). Ils ne peuvent donc pas être confirmés ni rattachés à l'implémentation livrée. Le seul modèle de production est AST/ESC-50. Toute comparaison de performances entre ces modèles serait infondée faute de protocole disponible.

## 4.5 Entraînement des modèles

**Non documenté dans le dépôt.** Les éléments vérifiables :

- Entraînement effectué **sur GPU Tesla T4 dans Google Colab** (README, COLAB_INSTRUCTIONS.md) ;
- artefact produit : `best_model_state_dict.pth` + `esc50_classes.json` + `preprocessor_config.json` ;
- la méthode de sauvegarde est `model.state_dict()` (commentaire dans `ast_inference.py` ligne 66).

La séparation train/validation/test, le nombre d'époques, la taille de batch, le learning rate, l'optimiseur, les callbacks et les techniques anti-overfitting **ne sont pas traçables** dans le code. Aucune métrique (accuracy, F1, confusion matrix) n'est enregistrée dans le dépôt — l'absence de dossiers `notebooks/`, `results/` ou `metrics/` est confirmée par l'audit.

**Stratégie de validation en production** : le système compense l'absence de métriques offline par une validation **en ligne** — le moteur temporel exige 3 confirmations sur 5 fenêtres avant alerte, ce qui agit comme un filtre de précision au niveau système.

## 4.6 Classification orientée sécurité

### 4.6.1 Ce qui est implémenté

La couche de décision est **entièrement configurable** dans `sound/audio/config.py` via `SAFETY_EVENTS` : les **50 classes ESC-50** y figurent, chacune avec `display_name`, `priority` (HIGH/MEDIUM/LOW), `threshold` (seuil de confiance 0,60–0,75), `title` et `message`.

Répartition actuelle (vérifiée par `/api/events`) :

| Priorité | Nb | Exemples |
|---|---|---|
| HIGH | 8 | glass_breaking, siren, fireworks, thunderstorm, car_horn, train, chainsaw, crackling_fire |
| MEDIUM | 10 | crying_baby, helicopter, dog, engine, door_wood_creaks, footsteps, clock_alarm, coughing, sneezing, airplane |
| LOW | 32 | rain, wind, animaux, objets domestiques, sons humains non critiques… |

Un second regroupement `SOUND_CATEGORIES` classe les 50 labels en 6 catégories sémantiques (danger, human, animal, household, nature, transport) — prévu pour l'analyse/UI mais **peu exploité** dans le code actuel.

### 4.6.2 Écart avec la taxonomie SAFE/ALERT/DANGER/CRITICAL

La spécification initiale proposait 4 niveaux (SAFE, ALERT, DANGER, CRITICAL). **L'implémentation utilise 3 niveaux** (LOW, MEDIUM, HIGH) et **toutes les classes génèrent des alertes** — il n'existe pas de classe "SAFE" ignorée : même `rain` ou `mouse_click` peuvent déclencher une alerte LOW si les seuils sont franchis. Le filtrage se fait côté utilisateur (`minimum_priority`, `muted_events`) plutôt que par une étiquette SAFE native.

### 4.6.3 Mécanismes de décision

- **Confiance** : softmax sur 50 logits → `confidence` ∈ [0,1]. Le seuil est comparé à la confiance de la **classe prédite** uniquement (pas de calibration, pas de temperature scaling).
- **Positivité** : `predicted_event == event AND confidence >= threshold` — évaluation par fenêtre.
- **Agrégation** : voir §4.7.
- **Faux positifs/négatifs** : non mesurés quantitativement (pas de jeu de test disponible). Le seul garde-fou est la règle temporelle + cooldown.
- **Sons inconnus** : aucun mécanisme de rejet — le softmax force toujours une classe parmi les 50 ; un aboiement de chien peut être classé `siren` si les features sont proches.

## 4.7 Temporal Engine et gestion des événements

`TemporalSafetyEngine` (`sound/agents/temporal_engine.py`) est la pièce maîtresse anti-faux-positifs. Pour **chaque session** et **chaque événement surveillé** (50), il maintient un `deque` d'historique de taille **5** (une entrée par fenêtre analysée : `{positive, confidence, timestamp_sec}`).

**Règle d'alerte** — toutes conditions requises :

```
alert_candidate = (len(history) == 5)
               AND (count_positifs >= 3)
               AND (timestamp_sec - last_alert_at >= 30 s)
```

Effets notables :

- **Fenêtre pleine obligatoire** : les 4 premières fenêtres d'une session ne peuvent jamais alerter (les tests le vérifient explicitement) — latence minimale ~5-9 s après le début du son.
- **Une observation = un événement** : la classe prédite au top-1 est comparée aux 50 seuils ; une classe non surveillée… *(correction d'audit : les 50 classes sont toutes surveillées, donc toute classe peut être positive si sa confiance dépasse son seuil)*.
- **Timestamps strictement croissants** : doublon ou désordre → `ValueError` (protection contre le ré-envoi de fenêtres).
- **Isolation par session** : historiques, cooldowns et `last_timestamp` indexés par `session_id` ; `reset_session` purge proprement ; `active_sessions()` liste les sessions vivantes.
- **Thread-safety** : `RLock` autour de toutes les mutations (le serveur FastAPI traite les fenêtres dans des threads via `asyncio.to_thread`).
- **Cooldown conditionné** : `commit_alert` n'est appelé **qu'après** acceptation des préférences — une alerte supprimée par l'utilisateur ne consomme pas le cooldown.

**Généralisation prévue mais non implémentée** : escalade de priorité (LOW→HIGH si persistance), fenêtre adaptative, détection de fin d'événement, fusion multi-classes.

## 4.8 Notifications et accessibilité

| Capacité | Implémenté | Détail |
|---|---|---|
| Notification visuelle | ✅ | Cartes d'alerte colorées par priorité (rouge/orange/bleu), page Alertes, badge "Nouveau" |
| Nom du son | ✅ | `display_name` + `title`/`message` affichés |
| Confiance | ✅ | Pourcentage affiché (ex. "88.6 %") |
| Codes couleur | ✅ | HIGH=rouge, MEDIUM=jaune, LOW=vert/bleu |
| Historique | ✅ | Table `analysis_history` + page Historique |
| Vibrations | ❌ | Non implémenté (nécessiterait app mobile / API Vibration) |
| Alertes sonores | ❌ | Inutile pour la cible ; non implémenté |
| Notifications push/navigateur | ❌ | `Notification API` non utilisée |
| Accessibilité UI | ⚠️ | Contraste correct, mais pas d'audit WCAG, pas de mode haut contraste, textes uniquement en français |

Le message d'alerte inclut `visual: true` et un `timestamp_utc` — le champ `visual` suggère une anticipation d'autres modalités (vibration, LED) non implémentées.

---

# 5. Développement Backend

## 5.1 Organisation

```
backend/app/
├── main.py                  # FastAPI app, CORS, lifespan (init DB + modèle)
├── api/
│   ├── routes.py            # REST : 13 endpoints
│   └── websocket_routes.py  # WS /ws/audio : streaming PCM16
├── services/sound_service.py# Singleton SoundService
├── database/
│   ├── models.py            # 3 tables SQLAlchemy
│   └── connection.py        # engine, SessionLocal, get_db, init_db
├── schemas/                 # Pydantic : audio.py, alert.py, preferences.py
├── repositories/            # alert/history/preferences_repository.py
│                            # ⚠️ implémentés mais NON utilisés par routes.py
├── models/                  # dataclasses domaine (alert.py...) — ⚠️ inutilisés
├── core/config.py           # chemins, CORS, formats acceptés
├── core/exceptions.py       # hiérarchie d'exceptions — ⚠️ peu utilisée
├── websocket_manager.py     # registre connexions WS
└── middleware/              # ⚠️ dossier vide
```

**Dette technique constatée** : les repositories, les modèles de domaine et les exceptions personnalisées existent mais ne sont pas câblés — `routes.py` requête SQLAlchemy directement. Cohérence partielle de l'architecture en couches.

## 5.2 Endpoints REST

| Méthode | Route | Description | Réponse |
|---|---|---|---|
| GET | `/` | Santé racine | `{message, version, status}` |
| GET | `/health` | Backend + modèle + DB | `{status, backend, model_loaded, model_device, database_connected}` |
| GET | `/model/info` | Infos modèle | `{model_type, num_classes:50, sample_rate, window_duration, device, classes[]}` |
| POST | `/api/audio/upload` | Analyse fichier | `AudioUploadResponse` (windows[], alerts[]) |
| GET | `/api/alerts` | Liste alertes | `[AlertResponse]` (skip/limit/unread_only) |
| GET | `/api/alerts/{id}` | Détail alerte | `AlertResponse` |
| PATCH | `/api/alerts/{id}/read` | Marquer lu | `{status, message}` |
| GET | `/api/history` | Historique analyses | `[{id, filename, duration_seconds, detected_events[], alerts_count, created_at}]` |
| GET | `/api/history/{id}` | Détail historique | idem |
| GET | `/api/preferences` | Préférences | `{enabled, minimum_priority, muted_events[]}` |
| PUT | `/api/preferences` | Modifier préférences | idem |
| GET | `/api/events` | 50 événements surveillés | `{events[{name, display_name, priority, threshold, title, message}]}` |
| DELETE | `/api/session/{id}` | Reset état temporel | `{status, message}` |
| WS | `/ws/audio` | Streaming audio | voir §7 |

**Exemple de flux upload** : `POST /api/audio/upload?session_id=…&preferences={"minimum_priority":"HIGH"}` en `multipart/form-data` → réponse JSON contenant `windows` (par fenêtre : `predicted_class`, `confidence`, `top_predictions`, `decision`, `reason`) et `alerts` (payloads d'alerte déjà persistés en base).

## 5.3 WebSocket `/ws/audio`

**Protocole** (vérifié en test E2E) :

- Client → serveur : trames **binaires PCM16 little-endian mono @16 kHz**, ou JSON `{"type":"START"|"STOP"|"ping"}` ;
- Serveur → client : `{"type":"connected"}` (avec `session_id`), `{"type":"status","state":"LISTENING"|"STOPPED"}`, `{"type":"analysis_result",…}`, `{"type":"alert","alert":{…}}`, `{"type":"pong"}`, `{"type":"error"}`.

**Mécanique serveur** : chaque connexion possède un `audio_buffer` (liste de float32) ; à chaque trame binaire reçue via `websocket.receive()`, les échantillons s'ajoutent au buffer ; tant que `len(buffer) ≥ 80 000` (5 s), on extrait une fenêtre, on avance le buffer de `HOP_SAMPLES` (16 000 = 1 s), on incrémente `current_timestamp` de 1 s, et on lance l'inférence dans `asyncio.to_thread` pour ne pas bloquer la boucle asyncio. Les alertes sont insérées en SQLite (`db.add/commit` par alerte) puis poussées au client. À la déconnexion (`finally`), `sound_service.reset_session(session_id)` purge l'état temporel.

## 5.4 Persistance

SQLite (`hearai_sound.db`, `sqlite:///./hearai_sound.db`), 3 tables :

- `alerts` : id, event, priority, confidence, title, message, session_id, audio_timestamp_sec, timestamp_utc, is_read, created_at — index sur event/priority/session_id/is_read ;
- `analysis_history` : id, session_id, filename, duration_seconds, num_windows, detected_events (JSON), alerts_count ;
- `user_preferences` : enabled, minimum_priority, muted_events (JSON), updated_at.

## 5.5 Gestion des erreurs et validation

- Upload : MIME whitelist (8 types), taille max 50 MB, JSON des préférences validé, fichier temporaire supprimé en `finally`, rollback DB sur erreur ;
- WS : messages JSON malformés ignorés, trames vides ignorées, exceptions d'inférence loguées et renvoyées en `{"type":"error"}` sans tuer la session ;
- SOUND : validations strictes (signal 1D fini non vide, timestamps croissants, confiance ∈ [0,1], classes JSON = 50 uniques) ;
- Health check : retourne `unhealthy` proprement si le modèle n'est pas chargé.

**Limites** : CORS `allow_origins=["*"]` (commenté "à restreindre en production"), pas d'authentification, pas de rate limiting, uploadsynchrone (l'inférence fichier bloque le worker le temps de l'analyse), `datetime.utcnow` déprécié, `Depends(get_db)` dans un endpoint WebSocket (session SQLAlchemy à longue durée de vie — fonctionne mais non conventionnel).

---

# 6. Développement Frontend

## 6.1 Stack et architecture

React 18 + Vite 5 + React Router 6 + Axios + Tailwind CSS + Recharts (graphique du dashboard) + lucide-react (icônes). Aucun framework UI lourd, aucun state manager externe — état local React (`useState`/`useEffect`/`useRef`).

## 6.2 Pages et routes

| Route | Page | Rôle |
|---|---|---|
| `/` | Dashboard | Santé backend/modèle, nombre d'alertes, répartition par priorité (camembert), alertes récentes |
| `/upload` | AudioUpload | Drag & drop fichier → `POST /api/audio/upload` → tableau des fenêtres + alertes |
| `/live` | LiveListening | **Page principale** : bouton micro, visualiseur, prédictions, alertes temps réel |
| `/alerts` | Alerts | Liste filtrable (toutes/non lues/HIGH/MEDIUM/LOW), marquage lu |
| `/history` | History | Analyses passées : fichier, durée, fenêtres, événements détectés, nb alertes |
| `/settings` | Settings | Toggle notifications, priorité minimale, **interrupteurs des 50 événements** |

## 6.3 Capture audio temps réel

Chaîne complète (fichiers : `public/audio-processor.js`, `src/services/liveAudioService.js`, `src/hooks/useLiveAudio.js`) :

1. `getUserMedia({channelCount:1, echoCancellation:false, noiseSuppression:false})` — volontairement sans traitement pour ne pas altérer les signatures spectrales ;
2. `AudioContext` (48 kHz typique) + `addModule('/audio-processor.js')` ;
3. `AudioWorkletNode` custom : copie l'entrée vers la sortie (requis par le spec) et poste chaque buffer Float32 au thread principal via `port.postMessage` avec transfert du buffer (zéro copie) ;
4. `GainNode` à **gain = 0** : le signal traverse le graphe pour être analysé mais n'est jamais joué → pas de Larsen ;
5. Rééchantillonnage linéaire vers 16 kHz, accumulation dans `audioBuffer` ;
6. Toutes les 80 000 échantillons → conversion Float32→PCM16 (clipping ±1, `0x8000/0x7FFF`) → `ws.send(ArrayBuffer)` binaire ;
7. Réception JSON → `handleMessage` → callbacks → hook `useLiveAudio` → composants.

**Machine à états** : `IDLE → CONNECTING → LISTENING ⇄ ERROR`, avec `isConnected` séparé. Les 10 dernières prédictions et 5 dernières alertes sont conservées (`slice(-9)`, `slice(-4)`). Durée d'écoute affichée via intervalle 1 s.

## 6.4 Choix de conception accessibilité

- Gros bouton micro central, états colorés explicites (gris/bleu/vert/rouge) ;
- alertes en cartes colorées avec titre explicite ("Siren detected" / message descriptif) plutôt que juste le label technique ;
- paramètres en langage simple ("Activer les notifications", "Priorité minimale") ;
- affichage du % de confiance pour la transparence ;
- aucune dépendance à l'audio de sortie — tout est visuel, conforme au public cible.

---

# 7. Intégration et communication

## 7.1 Parcours d'une donnée (écoute en direct)

```
Micro → getUserMedia → AudioWorklet (Float32@48k)
  → resample linéaire → 16kHz → PCM16 → ws.send(binaire)
  → websocket_routes : receive() → buffer float32
  → fenêtre 5s / hop 1s (timestamp croissant)
  → asyncio.to_thread → SoundService.process_stream_window
      → StreamingProcessor.process_window
          → ASTInference.predict_waveform
              → prepare_waveform (pad/tronq 80k)
              → ASTFeatureExtractor → tenseur
              → ASTForAudioClassification → logits → softmax
              → top-1 + top-5
          → SoundAgentCore.process_prediction
              → TemporalSafetyEngine.observe_window (historique 5)
              → pour chaque événement : seuil + 3/5 + cooldown
              → is_notification_allowed (prefs)
              → si OK : alert_request + commit_alert
  → JSON analysis_result → client (LivePredictions)
  → si alertes : INSERT SQLite + JSON alert → client (LiveAlerts)
```

## 7.2 Diagramme de séquence

```
Navigateur                Backend FastAPI              SOUND package          SQLite
   │  getUserMedia            │                          │                    │
   │  PCM16 binaire ─────────►│ receive()               │                    │
   │                          │ buffer 5s/1s             │                    │
   │                          │──to_thread──────────────►│ predict_waveform    │
   │                          │                          │ observe_window     │
   │                          │                          │◄── decision ─────── │
   │◄──── analysis_result ────│                          │                    │
   │                          │                          │ (si alerte)        │
   │                          │── INSERT alert ───────────────────────────────►│
   │◄──── alert (JSON) ───────│                          │                    │
   │  affichage carte         │                          │                    │
```

## 7.3 Incohérences d'intégration relevées

1. **Préférences non appliquées en live** : `websocket_routes.py` passe `preferences=None` à `process_stream_window` → `normalize_preferences(None)` → défauts. Les `muted_events` / `minimum_priority` de l'utilisateur sont **ignorés** pour l'écoute en direct (alors qu'ils sont honorés pour l'upload via query param). Bug fonctionnel réel.
2. **Double chemin de décision** : `AudioFilePipeline` (fichier) et `StreamingProcessor` (live) dupliquent la logique fenêtre→AST→agent — acceptable mais non factorisée.
3. **Incohérence de test** : `backend/tests/test_api.py` attend `len(events)==4` alors que `SAFETY_EVENTS` en contient 50 → test obsolète qui échouerait.
4. `process_audio_waveform` (bytes float32) existe dans le service mais **aucune route ne l'expose** — code mort partiel.
5. Horodatage `timestamp_sec` démarre à 0 par connexion WS ; pour l'upload il est relatif au début du fichier — cohérent dans les deux cas.

---

# 8. Tests et évaluation

## 8.1 Tests existants

| Suite | Fichier | Nb | Couverture réelle |
|---|---|---|---|
| Moteur temporel | `sound/tests/test_temporal_engine.py` | 6 | fenêtre pleine requise, seuil de confiance, cooldown 30 s, isolation sessions, rejet timestamps dupliqués |
| Préférences/config | `sound/tests/test_preferences.py` | 4 | normalisation, muted_events, minimum_priority, structure SAFETY_EVENTS |
| API backend | `backend/tests/test_api.py` | 8 | endpoints racine/health/model/events/preferences/alerts/history + rejets upload (type MIME, fichier vide) |

**Résultats** : les 11 tests SOUND passent (vérifié par `pytest`). Les tests backend nécessitent le chargement du modèle complet (TestClient → lifespan) — lourds mais fonctionnels ; `test_get_events` est **obsolète** (attend 4 événements).

## 8.2 Tests non couverts

- Aucune métrique de performance du modèle (accuracy/precision/recall/F1) — **données absentes du dépôt** ;
- Pas de test d'inférence AST (nécessiterait le .pth de 330 MB) ;
- Pas de test frontend (pas de Jest/RTL configuré) ;
- Pas de test d'accessibilité ;
- Pas de test de charge / multi-clients WebSocket simultanés ;
- Test E2E manuel réalisé : connexion WS → START → trame PCM16 → `analysis_result` avec `predicted_class="crickets"`, `confidence≈0.886` sur bruit ambiant — confirme la chaîne complète.

## 8.3 Évaluation honnête

Le système est **fonctionnellement vérifié** (pipeline complet + 11 tests unitaires), mais **non évalué quantitativement** : aucune courbe ROC, aucune matrice de confusion, aucun test en conditions réelles bruitées. Les seuils de confiance sont déclarés "expérimentaux" dans le docstring de `config.py`.

---

# 9. Difficultés rencontrées et solutions apportées

| Problème | Cause | Solution appliquée | Résultat |
|---|---|---|---|
| `MediaRecorder`/`ScriptProcessor` ne produisaient pas de flux exploitable | `MediaRecorder.stream` en lecture seule, décodage webm/opus impossible, `createScriptProcessor` sans `onaudioprocess` sur certains navigateurs | Migration vers **AudioWorklet** + envoi PCM brut | Capture continue fiable @48 kHz |
| `createAudioWorkletNode` absent | API non standard selon navigateur | Constructeur standard `new AudioWorkletNode(...)` | Compatible Chrome/Edge/Firefox |
| Port 8000 squatté | Processus orphelin (reloader uvicorn zombie) | Kill du PID + relance sans `--reload` | Backend stable ; WS non tuées par reload |
| `timestamp_sec=0` pour toutes les fenêtres | Pipeline fenêtré recalculait `start_sec` par appel | Nouveau `StreamingProcessor` + horodatage stream réel dans la route WS | Cooldown temporel fonctionnel |
| Crash `'bytes' KeyError` / `WebSocketDisconnected` | `receive()` retourne un dict de message ; disconnect ≠ exception | `receive()` + `message.get("bytes")`/`get("text")`, double except | Logs propres, sessions isolées |
| Inférence bloquait l'event loop | AST ~1-3 s/fenêtre sur CPU | `asyncio.to_thread` | API REST reste réactive pendant l'écoute |
| MLOps (DVC/MLflow/CI) puis suppression | Demande initiale puis rétractation | Suppression complète, commit propre | Repo final : 78 fichiers, tests conservés |
| Passage de 4 à 50 événements | Demande utilisateur | Extension `SAFETY_EVENTS` (50 entrées, seuils par événement) | `/api/events` → 50 événements ; test API obsolète |
| Rééchantillonnage | 48 kHz micro → 16 kHz modèle | Interpolation linéaire JS | Fonctionnel ; aliasing non filtré (limite connue) |
| Modèle 330 MB hors Git | Poids trop lourd pour Git | `.gitignore` + chargement depuis `sound/models/` | Clone légère ; dépendance HF pour la base |

**Problèmes NON résolus** (voir §10) : métriques d'entraînement absentes, préférences ignorées en live, classes d'alarme domestique absentes d'ESC-50, aliasing du rééchantillonnage, un seul label par fenêtre.

---

# 10. Limites et perspectives

## 10.1 Limites actuelles

1. **Vocabulaire fermé** : 50 classes ESC-50 uniquement — sons hors champ forcés dans la classe la plus proche ; pas de score de rejet "inconnu".
2. **Pas de vraies alarmes** : ESC-50 ne contient ni détecteur de fumée, ni interphone, ni sonnette — classes CRITICAL impossibles sans données supplémentaires.
3. **Classification mono-label** : un seul événement par fenêtre de 5 s ; un cri + une sirène simultanés ne produisent qu'un label.
4. **Latence** : ~5 s de fenêtre + ~1-3 s d'inférence CPU → alerte effective ~8-10 s après le début du son ; cooldown ajoute 30 s entre alertes identiques.
5. **Précision non quantifiée** : seuils expérimentaux non calibrés sur données réelles ; risk de faux positifs en environnement domestique bruité.
6. **Bug préférences live** : `muted_events`/`minimum_priority` non transmis au flux WebSocket (§7.3.1).
7. **Pas d'authentification / multi-utilisateur** : une seule ligne `user_preferences`, sessions non authentifiées, CORS ouvert.
8. **Ressources** : modèle 330 MB en RAM, inférence CPU lente, démarrage ~90 s ; buffer Python `list[float]` peu efficace.
9. **Accessibilité incomplète** : pas de vibration, pas de push, pas de tests WCAG, UI français uniquement.
10. **Tests backend fragiles** : `test_get_events` obsolète ; tests API dépendent du modèle complet.

## 10.2 Perspectives

- **Enrichir le dataset** : ajouter alarmes domestiques, interphones, claquements de porte, voix d'urgence (AudioSet, FSD50K, UrbanSound8K) ; envisager fine-tuning multi-label.
- **Modèle zero-shot (CLAP)** ou passage à AudioSet 527 classes pour couvrir "n'importe quel son" avec descriptions textuelles.
- **Multi-label / détection simultanée** : sigmoid par classe au lieu de softmax.
- **Réduction de latence** : GPU, quantification ONNX/TFLite, fenêtre adaptative, VAD pour ne traiter que l'activité.
- **Calibration** : temperature scaling, seuils appris sur un jeu de validation réel.
- **Corrections** : transmettre les préférences au WS, corriger `test_get_events`, factoriser pipeline/streaming, activer repositories.
- **Accessibilité** : API Notification + vibration (PWA), mode haut contraste, i18n.
- **Déploiement** : Dockerfile, auth JWT, PostgreSQL, monitoring.

---

# 11. Conclusion générale

HearAI Sound est un projet d'ingénierie complet et **fonctionnel** : il couvre la chaîne entière — de la capture micro navigateur à l'alerte persistée — avec une architecture propre en trois couches (package IA / API / UI). Le choix de l'AST fine-tuné sur ESC-50 est pertinent : modèle de référence pour les événements sonores courts, et la couche `SoundAgentCore` + `TemporalSafetyEngine` constitue une vraie valeur ajoutée en transformant des probabilités brutes en alertes fiables et anti-spam.

Les forces du projet : modularité du package `sound/` réutilisable, protocole WebSocket binaire efficace, moteur temporel rigoureux et testé, UI pensée pour le public malentendant, configuration des 50 événements exposée proprement à l'utilisateur.

Les faiblesses sont réelles et assumées : l'absence totale de métriques d'entraînement dans le dépôt, la couverture limitée aux 50 classes ESC-50 (sans alarmes domestiques), le mono-label, la latence CPU, et quelques incohérences d'intégration (préférences live, test obsolète, code mort partiel). La vision multi-agents initiale n'est pas implémentée — seul le Sound Agent existe.

HearAI Sound démontre qu'une assistance auditive temps réel est **techniquement réalisable** avec des outils grand public (navigateur + FastAPI + un modèle open-source). La suite logique est l'enrichissement des données, la calibration des seuils sur des environnements réels, et le passage à une classification multi-label pour approcher l'objectif d'un "oreille numérique" fiable.

---

# 12. Bibliographie et références

1. **Piczak, K. J.** (2015). *ESC: Dataset for Environmental Sound Classification*. Proceedings of the 23rd ACM International Conference on Multimedia (MM '15), pp. 1015–1018. — Dataset ESC-50.
2. **Gong, Y., Yu, J., & Glass, J.** (2021). *AST: Audio Spectrogram Transformer*. arXiv:2104.01778. — Architecture du modèle.
3. **Chen, S., et al.** (2020). *WavLM: Large-Scale Self-Supervised Pre-Training for Full Stack Speech Processing* — (contexte modèles audio, non utilisé).
4. **Hershey, S., et al.** (2017). *CNN Architectures for Large-Scale Audio Classification* — YAMNet (modèle cité mais absent du code).
5. **Wolf, T., et al.** (2020). *HuggingFace's Transformers: State-of-the-art Natural Language Processing* — `ASTFeatureExtractor` / `ASTForAudioClassification`.
6. **McFee, B., et al.** (2015). *librosa: Audio and Music Signal Analysis in Python*.
7. Documentation technique : FastAPI (https://fastapi.tiangolo.com), React (https://react.dev), Web Audio API / AudioWorklet (MDN), SQLAlchemy 2.0.
8. Références internes : `README.md`, `COLAB_INSTRUCTIONS.md`, `sound/README.md`, `sound/setup.py`.

---

# 13. Annexes

## Annexe A — Extrait `SAFETY_EVENTS` (config.py)

```python
SAFETY_EVENTS = {
    "glass_breaking": {"priority": "HIGH",   "threshold": 0.65, ...},
    "siren":          {"priority": "HIGH",   "threshold": 0.65, ...},
    "crackling_fire": {"priority": "HIGH",   "threshold": 0.60, ...},
    "crying_baby":    {"priority": "MEDIUM", "threshold": 0.70, ...},
    "door_wood_knock":{"priority": "LOW",    "threshold": 0.75, ...},
    "rain":           {"priority": "LOW",    "threshold": 0.60, ...},
    # ... 50 classes ESC-50 au total
}
TEMPORAL_WINDOW_SIZE = 5
TEMPORAL_MIN_POSITIVE = 3
COOLDOWN_SECONDS = 30.0
```

## Annexe B — Règle temporelle (TemporalSafetyEngine)

```python
positive = (predicted_event == event) and (confidence >= cfg["threshold"])
history.append({"positive": positive, ...})          # deque maxlen=5
temporal_pass = (len(history) == 5) and (count >= 3)
cooldown_active = (now - last_alert_at) < 30.0
alert_candidate = temporal_pass and not cooldown_active
```

## Annexe C — Protocole WebSocket (extrait réel)

```
C→S  [binary] PCM16LE mono 16kHz   (trames de ~160000 octets = 5 s)
C→S  {"type":"START"} / {"type":"STOP"} / {"type":"ping"}
S→C  {"type":"connected","session_id":"…","connection_id":"…"}
S→C  {"type":"status","state":"LISTENING"}
S→C  {"type":"analysis_result","predicted_class":"crickets",
       "confidence":0.886,"top_predictions":[…],"decision":"NO_ALERT"}
S→C  {"type":"alert","alert":{"event":"siren","priority":"HIGH",…}}
S→C  {"type":"status","state":"STOPPED"}
```

## Annexe D — Prétraitement AST (preprocessor_config.json)

```json
{
  "feature_extractor_type": "ASTFeatureExtractor",
  "sampling_rate": 16000,
  "num_mel_bins": 128,
  "max_length": 1024,
  "mean": -4.2677393, "std": 4.5689974,
  "do_normalize": true, "padding_side": "right"
}
```

## Annexe E — Inventaire fichiers clés

| Composant | Fichier | Rôle |
|---|---|---|
| Modèle | `sound/sound/audio/ast_inference.py` | Chargement AST + inférence |
| Pipeline fichier | `sound/sound/audio/audio_pipeline.py` | Fenêtrage fichiers |
| Pipeline stream | `sound/sound/audio/streaming_processor.py` | Fenêtre unique → agent |
| Config | `sound/sound/audio/config.py` | 50 événements, seuils, catégories |
| Agent | `sound/sound/agents/agent_core.py` | Décision alerte |
| Temporel | `sound/sound/agents/temporal_engine.py` | 3/5 + cooldown 30 s |
| Préférences | `sound/sound/agents/preferences.py` | Filtrage notifications |
| Service | `backend/app/services/sound_service.py` | Singleton backend↔sound |
| REST | `backend/app/api/routes.py` | 13 endpoints |
| WS | `backend/app/api/websocket_routes.py` | Streaming PCM16 |
| DB | `backend/app/database/models.py` | 3 tables |
| Capture | `frontend/public/audio-processor.js` | AudioWorklet |
| Service live | `frontend/src/services/liveAudioService.js` | WS + micro + resample |
| Page live | `frontend/src/pages/LiveListening.jsx` | UI écoute |

---

*Fin du rapport — rédigé à partir de l'audit du code source réel du dépôt HearAI_Sound (commit `94ded72`).*
