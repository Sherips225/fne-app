"""
Configuration de la base de données PostgreSQL
Gestion des sessions SQLAlchemy
"""
from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from typing import Generator
from app.config import settings

# Créer le moteur de base de données
engine = create_engine(
    settings.DATABASE_URL,
    pool_pre_ping=True,  # Vérifier la connexion avant utilisation
    pool_size=10,  # Nombre de connexions dans le pool
    max_overflow=20,  # Connexions supplémentaires possibles
    echo=settings.DEBUG  # Log SQL en mode debug
)

# Créer une factory de sessions
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base pour les modèles SQLAlchemy
Base = declarative_base()


def get_db() -> Generator[Session, None, None]:
    """
    Dependency pour obtenir une session de base de données
    Utilisé dans les endpoints FastAPI avec Depends(get_db)
    
    Yields:
        Session: Session SQLAlchemy
    
    Example:
        @app.get("/users")
        def get_users(db: Session = Depends(get_db)):
            users = db.query(User).all()
            return users
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    Initialise la base de données
    Crée toutes les tables si elles n'existent pas
    À appeler au démarrage de l'application
    """
    # Import des modèles pour créer les tables
    from app.models import user, client, facture, log
    
    Base.metadata.create_all(bind=engine)
    print("✅ Base de données initialisée")


def drop_db():
    """
    Supprime toutes les tables
    ⚠️ À utiliser uniquement en développement
    """
    Base.metadata.drop_all(bind=engine)
    print("⚠️  Toutes les tables ont été supprimées")