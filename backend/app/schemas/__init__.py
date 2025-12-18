"""
Package schemas - Importe tous les schémas Pydantic
"""
from app.schemas.user import (
    UserRegister,
    UserLogin,
    UserResponse,
    UserWithToken,
    UserUpdate,
    PasswordChange,
    ApiKeyFNEUpdate,
    Token,
    TokenData
)
from app.schemas.client import (
    ClientCreate,
    ClientUpdate,
    ClientResponse,
    ClientList
)
from app.schemas.facture import (
    FactureCreate,
    FactureUpdate,
    FactureResponse,
    FactureItemCreate,
    FactureItemResponse,
    AvoirCreate,
    AvoirItemCreate,
    ExcelUploadResponse,
    CertificationRequest,
    CertificationResponse,
    FactureList,
    FactureListFilters,
    CustomTaxItem
)
from app.schemas.log import (
    LogResponse,
    LogList,
    LogFilters
)

__all__ = [
    # User
    "UserRegister",
    "UserLogin",
    "UserResponse",
    "UserWithToken",
    "UserUpdate",
    "PasswordChange",
    "ApiKeyFNEUpdate",
    "Token",
    "TokenData",
    # Client
    "ClientCreate",
    "ClientUpdate",
    "ClientResponse",
    "ClientList",
    # Facture
    "FactureCreate",
    "FactureUpdate",
    "FactureResponse",
    "FactureItemCreate",
    "FactureItemResponse",
    "AvoirCreate",
    "AvoirItemCreate",
    "ExcelUploadResponse",
    "CertificationRequest",
    "CertificationResponse",
    "FactureList",
    "FactureListFilters",
    "CustomTaxItem",
    # Log
    "LogResponse",
    "LogList",
    "LogFilters"
]