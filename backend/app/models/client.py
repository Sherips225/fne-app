"""
Modèle SQLAlchemy pour la table clients
Représente les clients de chaque utilisateur
"""
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, CheckConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class Client(Base):
    """
    Modèle Client - Clients de chaque utilisateur
    Isolation stricte par user_id (multi-tenant)
    """
    __tablename__ = "clients"
    
    # ==================== IDENTIFIANT ====================
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # ==================== RELATION USER (MULTI-TENANT) ====================
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # ==================== INFORMATIONS CLIENT DGI ====================
    ncc = Column(String(20), nullable=True, index=True)  # NULL pour B2C, obligatoire pour B2B
    company_name = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=False)
    email = Column(String(255), nullable=True)
    rccm = Column(String(50), nullable=True)  # Registre du Commerce
    
    # ==================== ADRESSE ====================
    address = Column(Text, nullable=True)
    city = Column(String(100), nullable=True)
    country = Column(String(100), default="Côte d'Ivoire")
    
    # ==================== CATÉGORIE CLIENT ====================
    client_type = Column(String(10), nullable=False, default="B2C", index=True)
    # B2B: Entreprise avec NCC
    # B2C: Particulier
    # B2G: Institution gouvernementale
    # B2F: Client international
    
    # ==================== AUDIT ====================
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # ==================== CONTRAINTES ====================
    __table_args__ = (
        CheckConstraint(
            "client_type IN ('B2B', 'B2C', 'B2G', 'B2F')",
            name="chk_client_type"
        ),
        CheckConstraint(
            "(client_type = 'B2B' AND ncc IS NOT NULL) OR (client_type != 'B2B')",
            name="chk_b2b_requires_ncc"
        ),
    )
    
    # ==================== RELATIONS ====================
    user = relationship("User", back_populates="clients")
    factures = relationship("Facture", back_populates="client")
    
    def __repr__(self):
        return f"<Client {self.company_name} ({self.client_type})>"
    
    def to_dict(self):
        """Convertit le modèle en dictionnaire"""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "ncc": self.ncc,
            "company_name": self.company_name,
            "phone": self.phone,
            "email": self.email,
            "rccm": self.rccm,
            "address": self.address,
            "city": self.city,
            "country": self.country,
            "client_type": self.client_type,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }