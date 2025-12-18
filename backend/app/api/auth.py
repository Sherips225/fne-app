"""
Endpoints d'authentification
Login, Register, Token refresh
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from datetime import datetime

from app.database import get_db
from app.models.user import User
from app.models.log import Log
from app.schemas.user import UserRegister, UserLogin, UserWithToken, UserResponse, Token
from app.core.security import hash_password, verify_password, create_access_token
from loguru import logger

router = APIRouter()


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(user_data: UserRegister, db: Session = Depends(get_db)):
    """
    Inscription d'un nouvel utilisateur
    
    Args:
        user_data: Données d'inscription
        db: Session de base de données
    
    Returns:
        Utilisateur créé
    
    Raises:
        HTTPException: Si l'email ou le NCC existe déjà
    """
    # Vérifier si l'email existe déjà
    existing_user = db.query(User).filter(User.email == user_data.email).first()
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cet email est déjà utilisé"
        )
    
    # Vérifier si le NCC existe déjà
    existing_ncc = db.query(User).filter(User.company_ncc == user_data.company_ncc).first()
    if existing_ncc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Ce NCC est déjà enregistré"
        )
    
    # Créer l'utilisateur
    new_user = User(
        email=user_data.email,
        hashed_password=hash_password(user_data.password),
        full_name=user_data.full_name,
        company_name=user_data.company_name,
        company_ncc=user_data.company_ncc,
        is_active=True,
        is_verified=False  # À vérifier plus tard via email
    )
    
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    # Log de l'inscription
    log = Log(
        user_id=new_user.id,
        action="USER_REGISTER",
        status="SUCCESS",
        message=f"Nouvel utilisateur inscrit: {new_user.email}"
    )
    db.add(log)
    db.commit()
    
    logger.info(f"✅ Nouvel utilisateur inscrit: {new_user.email}")
    
    return new_user


@router.post("/login", response_model=UserWithToken)
def login(credentials: UserLogin, db: Session = Depends(get_db)):
    """
    Connexion d'un utilisateur
    
    Args:
        credentials: Email et mot de passe
        db: Session de base de données
    
    Returns:
        Token JWT et informations utilisateur
    
    Raises:
        HTTPException: Si les identifiants sont invalides
    """
    # Chercher l'utilisateur par email
    user = db.query(User).filter(User.email == credentials.email).first()
    
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect"
        )
    
    # Vérifier le mot de passe
    if not verify_password(credentials.password, user.hashed_password):
        # Log de la tentative échouée
        log = Log(
            user_id=user.id,
            action="LOGIN_FAILED",
            status="ERROR",
            message="Tentative de connexion avec mot de passe incorrect"
        )
        db.add(log)
        db.commit()
        
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Email ou mot de passe incorrect"
        )
    
    # Vérifier que le compte est actif
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Compte désactivé. Contactez l'administrateur."
        )
    
    # Créer le token JWT
    access_token = create_access_token(
        data={"sub": str(user.id), "email": user.email}
    )
    
    # Mettre à jour la date de dernière connexion
    user.last_login_at = datetime.utcnow()
    db.commit()
    
    # Log de la connexion réussie
    log = Log(
        user_id=user.id,
        action="LOGIN_SUCCESS",
        status="SUCCESS",
        message=f"Connexion réussie: {user.email}"
    )
    db.add(log)
    db.commit()
    
    logger.info(f"✅ Connexion réussie: {user.email}")
    
    return {
        "user": user,
        "access_token": access_token,
        "token_type": "bearer"
    }


@router.post("/logout")
def logout(db: Session = Depends(get_db)):
    """
    Déconnexion (côté serveur, pas de révocation de token)
    
    Note: Avec JWT, la déconnexion se fait côté client en supprimant le token.
    Ce endpoint est fourni pour la cohérence de l'API.
    """
    logger.info("Déconnexion demandée")
    
    return {
        "success": True,
        "message": "Déconnexion réussie"
    }