"""
Schémas Pydantic pour User
Validation des données entrantes et sortantes
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
from uuid import UUID


# ==================== SCHÉMAS D'AUTHENTIFICATION ====================

class UserRegister(BaseModel):
    """Schéma pour l'inscription d'un nouvel utilisateur"""
    email: EmailStr = Field(..., description="Email de l'utilisateur")
    password: str = Field(..., min_length=8, max_length=100, description="Mot de passe (min 8 caractères)")
    full_name: str = Field(..., min_length=2, max_length=255, description="Nom complet")
    company_name: str = Field(..., min_length=2, max_length=255, description="Nom de l'entreprise")
    company_ncc: str = Field(..., min_length=7, max_length=20, description="NCC de l'entreprise")
    
    @validator('password')
    def validate_password_strength(cls, v):
        """Valide la force du mot de passe"""
        if not any(char.isdigit() for char in v):
            raise ValueError('Le mot de passe doit contenir au moins un chiffre')
        if not any(char.isupper() for char in v):
            raise ValueError('Le mot de passe doit contenir au moins une majuscule')
        return v
    
    @validator('company_ncc')
    def validate_ncc_format(cls, v):
        """Valide le format du NCC (ex: 9606123E)"""
        v = v.strip().upper()
        if len(v) < 7:
            raise ValueError('Le NCC doit contenir au moins 7 caractères')
        return v


class UserLogin(BaseModel):
    """Schéma pour la connexion"""
    email: EmailStr
    password: str


class Token(BaseModel):
    """Schéma pour le token JWT"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Schéma pour les données contenues dans le token"""
    user_id: Optional[UUID] = None
    email: Optional[str] = None


# ==================== SCHÉMAS DE RÉPONSE ====================

class UserResponse(BaseModel):
    """Schéma de réponse pour un utilisateur (sans le password)"""
    id: UUID
    email: EmailStr
    full_name: str
    company_name: str
    company_ncc: str
    fne_environment: str
    is_active: bool
    is_verified: bool
    created_at: datetime
    last_login_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True  # Permet la conversion depuis ORM


class UserWithToken(BaseModel):
    """Schéma de réponse après connexion (user + token)"""
    user: UserResponse
    access_token: str
    token_type: str = "bearer"


# ==================== SCHÉMAS DE MISE À JOUR ====================

class UserUpdate(BaseModel):
    """Schéma pour la mise à jour d'un utilisateur"""
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    company_name: Optional[str] = Field(None, min_length=2, max_length=255)
    api_key_fne: Optional[str] = None
    fne_environment: Optional[str] = Field(None, pattern="^(test|production)$")
    
    class Config:
        from_attributes = True


class PasswordChange(BaseModel):
    """Schéma pour le changement de mot de passe"""
    current_password: str
    new_password: str = Field(..., min_length=8, max_length=100)
    
    @validator('new_password')
    def validate_password_strength(cls, v):
        """Valide la force du nouveau mot de passe"""
        if not any(char.isdigit() for char in v):
            raise ValueError('Le mot de passe doit contenir au moins un chiffre')
        if not any(char.isupper() for char in v):
            raise ValueError('Le mot de passe doit contenir au moins une majuscule')
        return v


# ==================== SCHÉMA API KEY FNE ====================

class ApiKeyFNEUpdate(BaseModel):
    """Schéma pour mettre à jour la clé API FNE"""
    api_key_fne: str = Field(..., min_length=10, description="Clé API FNE fournie par la DGI")
    fne_environment: str = Field("test", pattern="^(test|production)$", description="Environnement FNE")