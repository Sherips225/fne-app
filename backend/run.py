"""
Script de lancement rapide du serveur FastAPI
Usage: python run.py
"""
import uvicorn
import sys
from pathlib import Path

# Ajouter le répertoire parent au PYTHONPATH
sys.path.insert(0, str(Path(__file__).parent))

if __name__ == "__main__":
    print("=" * 60)
    print("🚀 LANCEMENT DU SERVEUR BACKEND FNE")
    print("=" * 60)
    print()
    print("📊 Documentation API:")
    print("   • Swagger UI: http://localhost:8000/api/docs")
    print("   • ReDoc:      http://localhost:8000/api/redoc")
    print()
    print("⌨️  Appuyez sur CTRL+C pour arrêter le serveur")
    print("=" * 60)
    print()
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )