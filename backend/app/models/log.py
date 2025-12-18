"""
Modèles SQLAlchemy pour les tables logs et custom_taxes
"""
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, CheckConstraint, Boolean, DECIMAL
from sqlalchemy.dialects.postgresql import UUID, JSONB, INET
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class Log(Base):
    """
    Modèle Log - Audit trail complet
    Enregistre toutes les actions importantes (conformité fiscale)
    """
    __tablename__ = "logs"
    
    # ==================== IDENTIFIANT ====================
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # ==================== RELATIONS ====================
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    facture_id = Column(UUID(as_uuid=True), ForeignKey("factures.id", ondelete="SET NULL"), nullable=True, index=True)
    
    # ==================== TYPE D'ACTION ====================
    action = Column(String(50), nullable=False, index=True)
    # Exemples: 'UPLOAD_EXCEL', 'SEND_TO_FNE', 'CERTIFICATION_SUCCESS', 
    # 'CERTIFICATION_ERROR', 'GENERATE_PDF', 'LOGIN', 'LOGOUT'
    
    # ==================== RÉSULTAT ====================
    status = Column(String(20), nullable=False, index=True)
    # 'SUCCESS', 'ERROR', 'WARNING', 'INFO'
    
    # ==================== DÉTAILS ====================
    message = Column(Text, nullable=True)
    error_code = Column(String(20), nullable=True)
    
    # ==================== PAYLOADS (AUDIT DGI) ====================
    request_payload = Column(JSONB, nullable=True)
    response_payload = Column(JSONB, nullable=True)
    
    # ==================== MÉTADONNÉES ====================
    ip_address = Column(INET, nullable=True)
    user_agent = Column(Text, nullable=True)
    
    # ==================== TIMESTAMP ====================
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    
    # ==================== CONTRAINTES ====================
    __table_args__ = (
        CheckConstraint("status IN ('SUCCESS', 'ERROR', 'WARNING', 'INFO')", name="chk_log_status"),
    )
    
    # ==================== RELATIONS ====================
    user = relationship("User", back_populates="logs")
    facture = relationship("Facture", back_populates="logs")
    
    def __repr__(self):
        return f"<Log {self.action} - {self.status}>"
    
    def to_dict(self):
        """Convertit le modèle en dictionnaire"""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id) if self.user_id else None,
            "facture_id": str(self.facture_id) if self.facture_id else None,
            "action": self.action,
            "status": self.status,
            "message": self.message,
            "error_code": self.error_code,
            "ip_address": str(self.ip_address) if self.ip_address else None,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }


class CustomTax(Base):
    """
    Modèle CustomTax - Catalogue des taxes personnalisées par utilisateur
    Permet de définir des taxes comme GRA, AIRSI, DTD, etc.
    """
    __tablename__ = "custom_taxes"
    
    # ==================== IDENTIFIANT ====================
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # ==================== RELATION USER ====================
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # ==================== INFORMATIONS TAXE ====================
    code = Column(String(20), nullable=False)  # 'GRA', 'AIRSI', 'DTD'
    name = Column(String(100), nullable=False)
    rate = Column(DECIMAL(5, 2), nullable=False)  # Taux en %
    
    # ==================== ACTIVATION ====================
    is_active = Column(Boolean, default=True, index=True)
    
    # ==================== AUDIT ====================
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # ==================== CONTRAINTES ====================
    __table_args__ = (
        # Une taxe unique par user et code
        # Ex: Un user ne peut avoir qu'une seule taxe "GRA"
        CheckConstraint("rate >= 0 AND rate <= 100", name="chk_tax_rate_valid"),
    )
    
    # ==================== RELATIONS ====================
    user = relationship("User", back_populates="custom_taxes")
    
    def __repr__(self):
        return f"<CustomTax {self.code} - {self.rate}%>"
    
    def to_dict(self):
        """Convertit le modèle en dictionnaire"""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "code": self.code,
            "name": self.name,
            "rate": float(self.rate),
            "is_active": self.is_active,
            "created_at": self.created_at.isoformat() if self.created_at else None
        }