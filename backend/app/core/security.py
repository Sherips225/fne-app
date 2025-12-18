"""
Module de sécurité
Gestion des mots de passe, JWT tokens, et chiffrement API KEY
"""
from datetime import datetime, timedelta
from typing import Optional
from jose import JWTError, jwt
from passlib.context import CryptContext
from cryptography.fernet import Fernet
from app.config import settings
from app.schemas.user import TokenData
from uuid import UUID

# Context pour le hashing des mots de passe (bcrypt)
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# Fernet pour le chiffrement des API KEY FNE
cipher_suite = Fernet(settings.ENCRYPTION_KEY.encode())


# ==================== GESTION DES MOTS DE PASSE ====================

def hash_password(password: str) -> str:
    """
    Hash un mot de passe avec bcrypt
    
    Args:
        password: Mot de passe en clair
        
    Returns:
        Mot de passe hashé
    """
    return pwd_context.hash(password)


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """
    Vérifie un mot de passe contre son hash
    
    Args:
        plain_password: Mot de passe en clair
        hashed_password: Mot de passe hashé
        
    Returns:
        True si le mot de passe est correct
    """
    return pwd_context.verify(plain_password, hashed_password)


# ==================== GESTION DES TOKENS JWT ====================

def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """
    Crée un token JWT d'accès
    
    Args:
        data: Données à encoder dans le token
        expires_delta: Durée de validité du token
        
    Returns:
        Token JWT encodé
    """
    to_encode = data.copy()
    
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    return encoded_jwt


def decode_access_token(token: str) -> Optional[TokenData]:
    """
    Décode et valide un token JWT
    
    Args:
        token: Token JWT à décoder
        
    Returns:
        TokenData si le token est valide, None sinon
    """
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        user_id: str = payload.get("sub")
        email: str = payload.get("email")
        
        if user_id is None:
            return None
        
        return TokenData(user_id=UUID(user_id), email=email)
    
    except JWTError:
        return None


# ==================== CHIFFREMENT API KEY FNE ====================

def encrypt_api_key(api_key: str) -> str:
    """
    Chiffre une API KEY FNE avec Fernet (AES-256)
    
    Args:
        api_key: API KEY en clair
        
    Returns:
        API KEY chiffrée (base64)
    """
    encrypted = cipher_suite.encrypt(api_key.encode())
    return encrypted.decode()


def decrypt_api_key(encrypted_api_key: str) -> str:
    """
    Déchiffre une API KEY FNE
    
    Args:
        encrypted_api_key: API KEY chiffrée
        
    Returns:
        API KEY en clair
    """
    decrypted = cipher_suite.decrypt(encrypted_api_key.encode())
    return decrypted.decode()


# ==================== GÉNÉRATION DE CLÉS ====================

def generate_encryption_key() -> str:
    """
    Génère une nouvelle clé de chiffrement Fernet
    
    Returns:
        Clé de chiffrement (base64)
    
    Example:
        >>> key = generate_encryption_key()
        >>> print(key)
        'nF_VG8Xg7sR3pT5wY9qL2zM6kH4bJ8eC1nA7vD0xU='
    """
    return Fernet.generate_key().decode()