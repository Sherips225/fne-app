"""
Endpoints de gestion des utilisateurs
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserResponse, UserUpdate, ApiKeyFNEUpdate, PasswordChange
from app.api.dependencies import get_current_user
from app.core.security import hash_password, verify_password, encrypt_api_key, decrypt_api_key
from loguru import logger

router = APIRouter()


@router.get("/me", response_model=UserResponse)
def get_current_user_info(current_user: User = Depends(get_current_user)):
    """
    Récupère les informations de l'utilisateur authentifié
    """
    return current_user


@router.put("/me", response_model=UserResponse)
def update_current_user(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Met à jour les informations de l'utilisateur authentifié
    """
    if user_data.full_name is not None:
        current_user.full_name = user_data.full_name
    
    if user_data.company_name is not None:
        current_user.company_name = user_data.company_name
    
    if user_data.fne_environment is not None:
        current_user.fne_environment = user_data.fne_environment
    
    db.commit()
    db.refresh(current_user)
    
    logger.info(f"✅ Utilisateur mis à jour: {current_user.email}")
    
    return current_user


@router.put("/me/api-key-fne")
def update_api_key_fne(
    api_key_data: ApiKeyFNEUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Met à jour la clé API FNE de l'utilisateur
    """
    # Chiffrer l'API KEY avant de la stocker
    encrypted_key = encrypt_api_key(api_key_data.api_key_fne)
    
    current_user.api_key_fne = encrypted_key
    current_user.fne_environment = api_key_data.fne_environment
    
    db.commit()
    
    logger.info(f"✅ API KEY FNE mise à jour pour: {current_user.email}")
    
    return {
        "success": True,
        "message": "API KEY FNE mise à jour avec succès",
        "environment": api_key_data.fne_environment
    }


@router.post("/me/change-password")
def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """
    Change le mot de passe de l'utilisateur
    """
    # Vérifier l'ancien mot de passe
    if not verify_password(password_data.current_password, current_user.hashed_password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Mot de passe actuel incorrect"
        )
    
    # Mettre à jour avec le nouveau mot de passe
    current_user.hashed_password = hash_password(password_data.new_password)
    
    db.commit()
    
    logger.info(f"✅ Mot de passe changé pour: {current_user.email}")
    
    return {
        "success": True,
        "message": "Mot de passe modifié avec succès"
    }