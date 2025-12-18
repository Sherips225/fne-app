"""
Application FastAPI principale
Point d'entrée de l'API backend FNE
"""
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from loguru import logger
import sys
from pathlib import Path

from app.config import settings
from app.database import init_db

# Import des routers API
from app.api import auth, users, clients, factures, fne

# Configuration des logs
logger.remove()
logger.add(
    sys.stdout,
    colorize=True,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan> - <level>{message}</level>"
)

# Créer les répertoires nécessaires
Path(settings.UPLOAD_DIR).mkdir(exist_ok=True)
Path(settings.PDF_DIR).mkdir(exist_ok=True)
Path("logs").mkdir(exist_ok=True)

# Initialiser l'application FastAPI
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="API de certification de factures FNE pour la DGI Côte d'Ivoire",
    docs_url="/api/docs" if settings.DEBUG else None,  # Swagger UI
    redoc_url="/api/redoc" if settings.DEBUG else None,  # ReDoc
)

# ==================== MIDDLEWARE CORS ====================

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ==================== MIDDLEWARE DE LOGGING ====================

@app.middleware("http")
async def log_requests(request: Request, call_next):
    """
    Log toutes les requêtes HTTP
    """
    logger.info(f"📥 {request.method} {request.url.path}")
    
    response = call_next(request)
    
    return await response

# ==================== GESTIONNAIRE D'ERREURS GLOBAL ====================

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Gestionnaire d'erreurs global
    Capture toutes les exceptions non gérées
    """
    logger.error(f"❌ Erreur non gérée: {str(exc)}")
    logger.exception(exc)
    
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": "Erreur interne du serveur",
            "detail": str(exc) if settings.DEBUG else "Une erreur est survenue"
        }
    )

# ==================== ÉVÉNEMENTS DE DÉMARRAGE/ARRÊT ====================

@app.on_event("startup")
async def startup_event():
    """
    Actions au démarrage de l'application
    """
    logger.info(f"🚀 Démarrage de {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"📊 Environnement: {settings.ENVIRONMENT}")
    logger.info(f"🌐 CORS origins: {settings.cors_origins_list}")
    
    # Initialiser la base de données
    try:
        init_db()
        logger.info("✅ Base de données initialisée")
    except Exception as e:
        logger.error(f"❌ Erreur initialisation DB: {str(e)}")

@app.on_event("shutdown")
async def shutdown_event():
    """
    Actions à l'arrêt de l'application
    """
    logger.info("🛑 Arrêt de l'application")

# ==================== ROUTES ====================

@app.get("/", tags=["Health"])
async def root():
    """
    Route racine - Health check
    """
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "environment": settings.ENVIRONMENT
    }

@app.get("/health", tags=["Health"])
async def health_check():
    """
    Health check endpoint
    """
    return {
        "status": "healthy",
        "timestamp": "2025-05-01T00:00:00Z"
    }

# ==================== INCLUSION DES ROUTERS API ====================

# Router d'authentification
app.include_router(
    auth.router,
    prefix="/api/auth",
    tags=["Authentication"]
)

# Router des utilisateurs
app.include_router(
    users.router,
    prefix="/api/users",
    tags=["Users"]
)

# Router des clients
app.include_router(
    clients.router,
    prefix="/api/clients",
    tags=["Clients"]
)

# Router des factures
app.include_router(
    factures.router,
    prefix="/api/factures",
    tags=["Factures"]
)

# Router FNE (certification)
app.include_router(
    fne.router,
    prefix="/api/fne",
    tags=["FNE Certification"]
)

# ==================== LANCEMENT DE L'APPLICATION ====================

if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "app.main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )