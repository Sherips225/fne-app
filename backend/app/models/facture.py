"""
Modèles SQLAlchemy pour les tables factures et facture_items
"""
from sqlalchemy import Column, String, DateTime, Text, ForeignKey, CheckConstraint, Boolean, Integer, DECIMAL, ARRAY
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
import uuid
from app.database import Base


class Facture(Base):
    """
    Modèle Facture - Factures principales
    Statuts: BROUILLON → ENVOYÉE → CERTIFIÉE/REJETÉE
    """
    __tablename__ = "factures"
    
    # ==================== IDENTIFIANT ====================
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # ==================== RELATIONS ====================
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    client_id = Column(UUID(as_uuid=True), ForeignKey("clients.id", ondelete="RESTRICT"), nullable=False, index=True)
    
    # ==================== TYPE DE FACTURE FNE ====================
    invoice_type = Column(String(20), nullable=False)  # 'sale', 'purchase'
    template = Column(String(10), nullable=False)  # 'B2B', 'B2C', 'B2G', 'B2F'
    
    # ==================== STATUT ====================
    status = Column(String(20), nullable=False, default="BROUILLON", index=True)
    # BROUILLON: Créée, non envoyée
    # ENVOYÉE: Envoyée à FNE, en attente
    # CERTIFIÉE: Certifiée par DGI
    # REJETÉE: Rejetée par DGI
    
    # ==================== FACTURE PARENTE (POUR AVOIRS) ====================
    parent_facture_id = Column(UUID(as_uuid=True), ForeignKey("factures.id", ondelete="SET NULL"), nullable=True, index=True)
    is_avoir = Column(Boolean, default=False)
    
    # ==================== INFORMATIONS DE PAIEMENT ====================
    payment_method = Column(String(20), nullable=False)
    # 'cash', 'card', 'check', 'mobile-money', 'transfer', 'deferred'
    
    # ==================== MONTANTS ====================
    total_ht = Column(DECIMAL(15, 2), nullable=False, default=0)
    total_discount = Column(DECIMAL(15, 2), default=0)
    total_tva = Column(DECIMAL(15, 2), nullable=False, default=0)
    total_ttc = Column(DECIMAL(15, 2), nullable=False, default=0)
    
    # ==================== DEVISES ÉTRANGÈRES (B2F) ====================
    foreign_currency = Column(String(10), nullable=True)
    foreign_currency_rate = Column(DECIMAL(10, 4), nullable=True)
    
    # ==================== POINT DE VENTE ====================
    point_of_sale = Column(String(100), nullable=True)
    establishment = Column(String(255), nullable=True)
    
    # ==================== MESSAGES ====================
    commercial_message = Column(Text, nullable=True)
    footer = Column(Text, nullable=True)
    
    # ==================== RNE ====================
    is_rne = Column(Boolean, default=False)
    rne_number = Column(String(50), nullable=True)
    
    # ==================== RÉPONSE API FNE ====================
    fne_reference = Column(String(50), unique=True, nullable=True, index=True)
    fne_token = Column(Text, nullable=True)
    fne_qr_code_url = Column(Text, nullable=True)
    fne_balance_sticker = Column(Integer, nullable=True)
    fne_warning = Column(Boolean, default=False)
    
    # Payloads complets (JSONB pour audit)
    fne_response_json = Column(JSONB, nullable=True)
    fne_request_json = Column(JSONB, nullable=True)
    
    # ==================== FICHIERS ====================
    excel_file_path = Column(Text, nullable=True)
    pdf_file_path = Column(Text, nullable=True)
    
    # ==================== ERREURS ====================
    error_message = Column(Text, nullable=True)
    error_code = Column(String(10), nullable=True)
    
    # ==================== AUDIT ====================
    created_at = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    sent_to_fne_at = Column(DateTime(timezone=True), nullable=True)
    certified_at = Column(DateTime(timezone=True), nullable=True)
    
    # ==================== CONTRAINTES ====================
    __table_args__ = (
        CheckConstraint("invoice_type IN ('sale', 'purchase')", name="chk_invoice_type"),
        CheckConstraint("template IN ('B2B', 'B2C', 'B2G', 'B2F')", name="chk_template"),
        CheckConstraint("status IN ('BROUILLON', 'ENVOYÉE', 'CERTIFIÉE', 'REJETÉE')", name="chk_status"),
        CheckConstraint("payment_method IN ('cash', 'card', 'check', 'mobile-money', 'transfer', 'deferred')", name="chk_payment_method"),
        CheckConstraint(
            "(status = 'CERTIFIÉE' AND fne_reference IS NOT NULL) OR (status != 'CERTIFIÉE')",
            name="chk_certified_has_reference"
        ),
    )
    
    # ==================== RELATIONS ====================
    user = relationship("User", back_populates="factures")
    client = relationship("Client", back_populates="factures")
    items = relationship("FactureItem", back_populates="facture", cascade="all, delete-orphan")
    logs = relationship("Log", back_populates="facture", cascade="all, delete-orphan")
    parent_facture = relationship("Facture", remote_side=[id], backref="avoirs")
    
    def __repr__(self):
        return f"<Facture {self.fne_reference or self.id} - {self.status}>"
    
    def to_dict(self):
        """Convertit le modèle en dictionnaire"""
        return {
            "id": str(self.id),
            "user_id": str(self.user_id),
            "client_id": str(self.client_id),
            "invoice_type": self.invoice_type,
            "template": self.template,
            "status": self.status,
            "is_avoir": self.is_avoir,
            "payment_method": self.payment_method,
            "total_ht": float(self.total_ht),
            "total_discount": float(self.total_discount) if self.total_discount else 0,
            "total_tva": float(self.total_tva),
            "total_ttc": float(self.total_ttc),
            "foreign_currency": self.foreign_currency,
            "foreign_currency_rate": float(self.foreign_currency_rate) if self.foreign_currency_rate else None,
            "point_of_sale": self.point_of_sale,
            "establishment": self.establishment,
            "fne_reference": self.fne_reference,
            "fne_token": self.fne_token,
            "fne_balance_sticker": self.fne_balance_sticker,
            "pdf_file_path": self.pdf_file_path,
            "error_message": self.error_message,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "certified_at": self.certified_at.isoformat() if self.certified_at else None,
            "items": [item.to_dict() for item in self.items] if self.items else []
        }


class FactureItem(Base):
    """
    Modèle FactureItem - Lignes de facture
    """
    __tablename__ = "facture_items"
    
    # ==================== IDENTIFIANT ====================
    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    
    # ==================== RELATION ====================
    facture_id = Column(UUID(as_uuid=True), ForeignKey("factures.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # ==================== ORDRE ====================
    line_number = Column(Integer, nullable=False)
    
    # ==================== INFORMATIONS ARTICLE ====================
    reference = Column(String(100), nullable=True)
    description = Column(Text, nullable=False)
    
    # ==================== QUANTITÉ ET PRIX ====================
    quantity = Column(DECIMAL(15, 3), nullable=False)
    measurement_unit = Column(String(20), nullable=True)
    amount = Column(DECIMAL(15, 2), nullable=False)  # Prix unitaire HT
    
    # ==================== REMISE ====================
    discount = Column(DECIMAL(15, 2), default=0)
    
    # ==================== TVA ====================
    taxes = Column(ARRAY(String), nullable=False)  # ['TVA', 'TVAB']
    tva_amount = Column(DECIMAL(15, 2), default=0)
    
    # ==================== TAXES PERSONNALISÉES ====================
    custom_taxes = Column(JSONB, nullable=True)  # [{name: 'GRA', amount: 5}]
    custom_taxes_amount = Column(DECIMAL(15, 2), default=0)
    
    # ==================== MONTANTS CALCULÉS ====================
    total_ht = Column(DECIMAL(15, 2), nullable=False)
    total_ttc = Column(DECIMAL(15, 2), nullable=False)
    
    # ==================== FNE ITEM ID (pour avoirs) ====================
    fne_item_id = Column(UUID(as_uuid=True), nullable=True)
    
    # ==================== AUDIT ====================
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
    
    # ==================== CONTRAINTES ====================
    __table_args__ = (
        CheckConstraint("quantity > 0", name="chk_quantity_positive"),
        CheckConstraint("amount >= 0", name="chk_amount_positive"),
        CheckConstraint("discount >= 0 AND discount <= 100", name="chk_discount_valid"),
    )
    
    # ==================== RELATIONS ====================
    facture = relationship("Facture", back_populates="items")
    
    def __repr__(self):
        return f"<FactureItem {self.description} - {self.quantity} x {self.amount}>"
    
    def to_dict(self):
        """Convertit le modèle en dictionnaire"""
        return {
            "id": str(self.id),
            "facture_id": str(self.facture_id),
            "line_number": self.line_number,
            "reference": self.reference,
            "description": self.description,
            "quantity": float(self.quantity),
            "measurement_unit": self.measurement_unit,
            "amount": float(self.amount),
            "discount": float(self.discount) if self.discount else 0,
            "taxes": self.taxes,
            "tva_amount": float(self.tva_amount),
            "custom_taxes": self.custom_taxes,
            "total_ht": float(self.total_ht),
            "total_ttc": float(self.total_ttc),
            "fne_item_id": str(self.fne_item_id) if self.fne_item_id else None
        }