"""Lanceur backend SANS rechargement automatique.

`python -m app.main` utilise reload=True (WatchFiles) : chaque modification
de fichier .py redémarre le serveur et recharge le modèle AST (~90 s),
ce qui coupe les WebSocket et ralentit fortement les tests.

Usage : .\\venv\\Scripts\\python.exe run.py
"""
import uvicorn

if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
        log_level="info",
    )
