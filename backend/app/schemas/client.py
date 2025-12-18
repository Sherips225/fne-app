"""
Schémas Pydantic pour Client
"""
from pydantic import BaseModel, EmailStr, Field, validator
from typing import Optional
from datetime import datetime
from uuid import UUID


# ==================== SCHÉMAS DE CRÉATION ====================

class ClientCreate(BaseModel):
    """Schéma pour la création d'un client"""
    ncc: Optional[str] = Field(None, max_length=20, description="NCC (obligatoire pour B2B)")
    company_name: str = Field(..., min_length=2, max_length=255, description="Nom du client")
    phone: str = Field(..., min_length=8, max_length=20, description="Téléphone")
    email: Optional[EmailStr] = Field(None, description="Email du client")
    rccm: Optional[str] = Field(None, max_length=50, description="RCCM")
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    country: str = Field("Côte d'Ivoire", max_length=100)
    client_type: str = Field("B2C", pattern="^(B2B|B2C|B2G|B2F)$", description="Type de client")
    
    @validator('ncc', 'company_name')
    def strip_whitespace(cls, v):
        """Supprime les espaces en début et fin"""
        return v.strip() if v else v
    
    @validator('ncc')
    def validate_b2b_ncc(cls, v, values):
        """Valide que les clients B2B ont un NCC"""
        client_type = values.get('client_type')
        if client_type == 'B2B' and not v:
            raise ValueError('Le NCC est obligatoire pour les clients B2B')
        return v


# ==================== SCHÉMAS DE MISE À JOUR ====================

class ClientUpdate(BaseModel):
    """Schéma pour la mise à jour d'un client"""
    ncc: Optional[str] = Field(None, max_length=20)
    company_name: Optional[str] = Field(None, min_length=2, max_length=255)
    phone: Optional[str] = Field(None, min_length=8, max_length=20)
    email: Optional[EmailStr] = None
    rccm: Optional[str] = Field(None, max_length=50)
    address: Optional[str] = None
    city: Optional[str] = Field(None, max_length=100)
    country: Optional[str] = Field(None, max_length=100)
    client_type: Optional[str] = Field(None, pattern="^(B2B|B2C|B2G|B2F)$")


# ==================== SCHÉMAS DE RÉPONSE ====================

class ClientResponse(BaseModel):
    """Schéma de réponse pour un client"""
    id: UUID
    user_id: UUID
    ncc: Optional[str]
    company_name: str
    phone: str
    email: Optional[str]
    rccm: Optional[str]
    address: Optional[str]
    city: Optional[str]
    country: str
    client_type: str
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


# ==================== SCHÉMAS DE LISTE ====================

class ClientList(BaseModel):
    """Schéma de réponse pour une liste de clients"""
    clients: list[ClientResponse]
    total: int
    page: int
    page_size: int