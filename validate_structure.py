"""Script de validation de la structure du projet HearAI Sound."""
import os
import sys
from pathlib import Path

def validate_structure():
    """Valide que tous les fichiers nécessaires sont présents."""
    project_root = Path(__file__).parent
    errors = []
    warnings = []

    # Vérifier la structure backend
    backend_files = [
        "backend/app/__init__.py",
        "backend/app/main.py",
        "backend/app/api/__init__.py",
        "backend/app/api/routes.py",
        "backend/app/schemas/__init__.py",
        "backend/app/schemas/audio.py",
        "backend/app/schemas/alert.py",
        "backend/app/database/__init__.py",
        "backend/app/database/models.py",
        "backend/app/database/connection.py",
        "backend/app/services/__init__.py",
        "backend/app/services/sound_service.py",
        "backend/app/sound_agent/__init__.py",
        "backend/app/sound_agent/agent_core.py",
        "backend/app/sound_agent/ast_inference.py",
        "backend/app/sound_agent/audio_pipeline.py",
        "backend/app/sound_agent/config.py",
        "backend/app/sound_agent/preferences.py",
        "backend/app/sound_agent/temporal_engine.py",
        "backend/requirements.txt",
        "backend/.env.example",
        "backend/tests/__init__.py",
        "backend/tests/test_api.py",
    ]

    for file_path in backend_files:
        full_path = project_root / file_path
        if not full_path.exists():
            errors.append(f"Manquant: {file_path}")

    # Vérifier la structure frontend
    frontend_files = [
        "frontend/package.json",
        "frontend/vite.config.js",
        "frontend/index.html",
        "frontend/.env.example",
        "frontend/src/main.jsx",
        "frontend/src/App.jsx",
        "frontend/src/index.css",
        "frontend/src/components/Layout.jsx",
        "frontend/src/services/api.js",
        "frontend/src/hooks/useApi.js",
        "frontend/src/pages/Dashboard.jsx",
        "frontend/src/pages/AudioUpload.jsx",
        "frontend/src/pages/LiveListen.jsx",
        "frontend/src/pages/Alerts.jsx",
        "frontend/src/pages/History.jsx",
        "frontend/src/pages/Settings.jsx",
    ]

    for file_path in frontend_files:
        full_path = project_root / file_path
        if not full_path.exists():
            errors.append(f"Manquant: {file_path}")

    # Vérifier les modèles
    model_files = [
        "models/ast_esc50/best_model_state_dict.pth",
        "models/ast_esc50/esc50_classes.json",
        "models/ast_esc50/preprocessor_config.json",
    ]

    for file_path in model_files:
        full_path = project_root / file_path
        if not full_path.exists():
            warnings.append(f"Manquant (optionnel): {file_path}")

    # Vérifier la documentation
    doc_files = [
        "README.md",
        "COLAB_INSTRUCTIONS.md",
    ]

    for file_path in doc_files:
        full_path = project_root / file_path
        if not full_path.exists():
            errors.append(f"Manquant: {file_path}")

    # Afficher les résultats
    print("=" * 60)
    print("Validation de la structure du projet HearAI Sound")
    print("=" * 60)

    if errors:
        print(f"\n[X] Erreurs ({len(errors)}):")
        for error in errors:
            print(f"  - {error}")
    else:
        print("\n[OK] Tous les fichiers requis sont presents")

    if warnings:
        print(f"\n[!] Avertissements ({len(warnings)}):")
        for warning in warnings:
            print(f"  - {warning}")

    if not errors and not warnings:
        print("\n[SUCCESS] La structure du projet est complete et valide!")
        return True
    elif not errors:
        print("\n[OK] Structure valide (avec avertissements)")
        return True
    else:
        print("\n[ERROR] Structure invalide")
        return False

if __name__ == "__main__":
    success = validate_structure()
    sys.exit(0 if success else 1)
