"""
Schémas Pydantic pour Facture
Conformité stricte avec l'API FNE DGI
"""
from pydantic import BaseModel, Field, validator
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID
from decimal import Decimal


# ==================== SCHÉMAS POUR LES ITEMS ====================

class CustomTaxItem(BaseModel):
    """Taxe personnalisée sur un item"""
    name: str = Field(..., description="Nom de la taxe (ex: GRA, AIRSI)")
    amount: float = Field(..., ge=0, le=100, description="Taux de la taxe en %")


class FactureItemCreate(BaseModel):
    """Schéma pour la création d'un item de facture"""
    reference: Optional[str] = Field(None, max_length=100, description="Référence article")
    description: str = Field(..., min_length=1, description="Désignation de l'article")
    quantity: float = Field(..., gt=0, description="Quantité")
    measurement_unit: Optional[str] = Field(None, max_length=20, description="Unité de mesure")
    amount: float = Field(..., ge=0, description="Prix unitaire HT")
    discount: float = Field(0, ge=0, le=100, description="Remise sur article en %")
    taxes: List[str] = Field(..., description="Types de TVA (TVA, TVAB, TVAC, TVAD)")
    custom_taxes: Optional[List[CustomTaxItem]] = Field(None, description="Taxes personnalisées")
    
    @validator('taxes')
    def validate_taxes(cls, v):
        """Valide les types de TVA"""
        valid_taxes = ['TVA', 'TVAB', 'TVAC', 'TVAD']
        for tax in v:
            if tax not in valid_taxes:
                raise ValueError(f'Type de TVA invalide: {tax}. Valeurs possibles: {valid_taxes}')
        return v


class FactureItemResponse(BaseModel):
    """Schéma de réponse pour un item de facture"""
    id: UUID
    facture_id: UUID
    line_number: int
    reference: Optional[str]
    description: str
    quantity: Decimal
    measurement_unit: Optional[str]
    amount: Decimal
    discount: Decimal
    taxes: List[str]
    tva_amount: Decimal
    custom_taxes: Optional[Dict[str, Any]]
    total_ht: Decimal
    total_ttc: Decimal
    fne_item_id: Optional[UUID]
    
    class Config:
        from_attributes = True


# ==================== SCHÉMAS POUR LES FACTURES ====================

class FactureCreate(BaseModel):
    """Schéma pour la création d'une facture"""
    client_id: UUID = Field(..., description="ID du client")
    invoice_type: str = Field("sale", pattern="^(sale|purchase)$", description="Type de facture")
    template: str = Field(..., pattern="^(B2B|B2C|B2G|B2F)$", description="Template FNE")
    payment_method: str = Field(
        ..., 
        pattern="^(cash|card|check|mobile-money|transfer|deferred)$",
        description="Méthode de paiement"
    )
    
    # Point de vente
    point_of_sale: Optional[str] = Field(None, max_length=100)
    establishment: Optional[str] = Field(None, max_length=255)
    
    # Messages
    commercial_message: Optional[str] = None
    footer: Optional[str] = None
    
    # Devises (B2F)
    foreign_currency: Optional[str] = Field(None, max_length=10)
    foreign_currency_rate: Optional[float] = Field(None, gt=0)
    
    # RNE
    is_rne: bool = Field(False, description="Est-ce lié à un RNE?")
    rne_number: Optional[str] = Field(None, max_length=50)
    
    # Remise globale
    discount: float = Field(0, ge=0, le=100, description="Remise globale en %")
    
    # Items
    items: List[FactureItemCreate] = Field(..., min_items=1, description="Lignes de facture")
    
    # Taxes personnalisées globales
    custom_taxes: Optional[List[CustomTaxItem]] = None
    
    @validator('rne_number')
    def validate_rne(cls, v, values):
        """Valide que si is_rne=True, rne_number est fourni"""
        is_rne = values.get('is_rne', False)
        if is_rne and not v:
            raise ValueError('Le numéro RNE est obligatoire si is_rne=True')
        return v
    
    @validator('foreign_currency_rate')
    def validate_foreign_currency(cls, v, values):
        """Valide que si foreign_currency est fourni, le rate aussi"""
        foreign_currency = values.get('foreign_currency')
        if foreign_currency and not v:
            raise ValueError('Le taux de change est obligatoire pour les devises étrangères')
        if not foreign_currency and v:
            raise ValueError('La devise étrangère doit être spécifiée')
        return v


class FactureUpdate(BaseModel):
    """Schéma pour la mise à jour d'une facture (avant envoi FNE)"""
    payment_method: Optional[str] = Field(None, pattern="^(cash|card|check|mobile-money|transfer|deferred)$")
    point_of_sale: Optional[str] = None
    establishment: Optional[str] = None
    commercial_message: Optional[str] = None
    footer: Optional[str] = None


class FactureResponse(BaseModel):
    """Schéma de réponse pour une facture"""
    id: UUID
    user_id: UUID
    client_id: UUID
    invoice_type: str
    template: str
    status: str
    is_avoir: bool
    payment_method: str
    total_ht: Decimal
    total_discount: Decimal
    total_tva: Decimal
    total_ttc: Decimal
    foreign_currency: Optional[str]
    foreign_currency_rate: Optional[Decimal]
    point_of_sale: Optional[str]
    establishment: Optional[str]
    commercial_message: Optional[str]
    footer: Optional[str]
    is_rne: bool
    rne_number: Optional[str]
    fne_reference: Optional[str]
    fne_token: Optional[str]
    fne_balance_sticker: Optional[int]
    fne_warning: bool
    pdf_file_path: Optional[str]
    error_message: Optional[str]
    error_code: Optional[str]
    created_at: datetime
    updated_at: datetime
    sent_to_fne_at: Optional[datetime]
    certified_at: Optional[datetime]
    items: List[FactureItemResponse]
    
    class Config:
        from_attributes = True


# ==================== SCHÉMAS POUR AVOIR ====================

class AvoirItemCreate(BaseModel):
    """Item pour la création d'un avoir"""
    id: UUID = Field(..., description="ID de l'item de la facture d'origine")
    quantity: float = Field(..., gt=0, description="Quantité à retourner")


class AvoirCreate(BaseModel):
    """Schéma pour la création d'un avoir (refund)"""
    items: List[AvoirItemCreate] = Field(..., min_items=1, description="Items à retourner")


# ==================== SCHÉMAS POUR EXCEL UPLOAD ====================

class ExcelUploadResponse(BaseModel):
    """Schéma de réponse après upload Excel"""
    facture_id: UUID
    status: str
    message: str
    total_items: int
    total_ht: float
    total_ttc: float


# ==================== SCHÉMAS POUR CERTIFICATION FNE ====================

class CertificationRequest(BaseModel):
    """Schéma de requête pour certifier une facture"""
    facture_id: UUID


class CertificationResponse(BaseModel):
    """Schéma de réponse après certification FNE"""
    success: bool
    facture_id: UUID
    fne_reference: Optional[str]
    fne_token: Optional[str]
    qr_code_url: Optional[str]
    pdf_url: Optional[str]
    message: str
    error: Optional[str]


# ==================== SCHÉMAS POUR LISTE ET FILTRES ====================

class FactureListFilters(BaseModel):
    """Filtres pour la liste des factures"""
    status: Optional[str] = Field(None, pattern="^(BROUILLON|ENVOYÉE|CERTIFIÉE|REJETÉE)$")
    client_id: Optional[UUID] = None
    invoice_type: Optional[str] = Field(None, pattern="^(sale|purchase)$")
    date_from: Optional[datetime] = None
    date_to: Optional[datetime] = None
    page: int = Field(1, ge=1)
    page_size: int = Field(20, ge=1, le=100)


class FactureList(BaseModel):
    """Schéma de réponse pour une liste de factures"""
    factures: List[FactureResponse]
    total: int
    page: int
    page_size: int
    total_pages: int