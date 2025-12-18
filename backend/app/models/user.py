"""
Modèle SQLAlchemy pour la table users
Représente les utilisateurs de l'application (entreprises)
"""
from sqlalchemy import Column, String, Boolean, DateTime, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class User(Base):
    """
    Modèle User - Utilisateurs/Entreprises de l'application
    Chaque user a son propre espace isolé (multi-tenant)
    """
    __tablename__ = "users"
    
    # ==================== IDENTIFIANT ====================
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # ==================== AUTHENTIFICATION ====================
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    # ==================== INFORMATIONS ENTREPRISE ====================
    full_name = Column(String(255), nullable=False)
    company_name = Column(String(255), nullable=False)
    company_ncc = Column(String(20), unique=True, nullable=False, index=True)
    
    # ==================== API FNE CONFIGURATION ====================
    api_key_fne = Column(Text, nullable=True)  # Clé API chiffrée
    fne_environment = Column(String(20), default="test")  # 'test' ou 'production'
    
    # ==================== GESTION DU COMPTE ====================
    is_active = Column(Boolean, default=True, index=True)
    is_verified = Column(Boolean, default=False)
    email_verified_at = Column(DateTime(timezone=True), nullable=True)
    
    # ==================== AUDIT ====================
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    last_login_at = Column(DateTime(timezone=True), nullable=True)
    
    # ==================== RELATIONS ====================
    clients = relationship("Client", back_populates="user", cascade="all, delete-orphan")
    factures = relationship("Facture", back_populates="user", cascade="all, delete-orphan")
    logs = relationship("Log", back_populates="user", cascade="all, delete-orphan")
    custom_taxes = relationship("CustomTax", back_populates="user", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.email} - {self.company_name}>"
    
    def to_dict(self):
        """Convertit le modèle en dictionnaire (sans le password)"""
        return {
            "id": str(self.id),
            "email": self.email,
            "full_name": self.full_name,
            "company_name": self.company_name,
            "company_ncc": self.company_ncc,
            "fne_environment": self.fne_environment,
            "is_active": self.is_active,
            "is_verified": self.is_verified,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "last_login_at": self.last_login_at.isoformat() if self.last_login_at else None
        }