"""
Configuration de l'application FNE
Charge les variables d'environnement et fournit une configuration centralisée
"""
from pydantic_settings import BaseSettings
from typing import List
from functools import lru_cache


class Settings(BaseSettings):
    """Configuration de l'application chargée depuis .env"""
    
    # ==================== APPLICATION ====================
    APP_NAME: str = "FNE Certification Platform"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # ==================== SERVEUR ====================
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    
    # ==================== BASE DE DONNÉES ====================
    DATABASE_URL: str
    
    # ==================== SÉCURITÉ ====================
    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24 heures
    ENCRYPTION_KEY: str
    
    # ==================== API FNE DGI ====================
    FNE_TEST_URL: str = "http://54.247.95.108/ws"
    FNE_TEST_VERIFICATION_URL: str = "http://54.247.95.108/fr/verification"
    FNE_PROD_URL: str = ""
    FNE_PROD_VERIFICATION_URL: str = ""
    
    # ==================== CORS ====================
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:5173"
    
    @property
    def cors_origins_list(self) -> List[str]:
        """Convertit la string CORS en liste"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]
    
    # ==================== FICHIERS ====================
    UPLOAD_DIR: str = "./uploads"
    PDF_DIR: str = "./pdfs"
    MAX_UPLOAD_SIZE_MB: int = 10
    
    # ==================== EMAIL ====================
    SMTP_HOST: str = "smtp.gmail.com"
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    EMAILS_FROM_EMAIL: str = "noreply@fne.ci"
    EMAILS_FROM_NAME: str = "FNE Platform"
    
    # ==================== LOGS ====================
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    # ==================== RATE LIMITING ====================
    RATE_LIMIT_ENABLED: bool = True
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_PERIOD: int = 60
    
    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """
    Retourne une instance singleton de Settings
    Cache le résultat pour éviter de recharger le fichier .env
    """
    return Settings()


# Instance globale des settings
settings = get_settings()


# ==================== CONSTANTES FNE ====================

# Types de factures FNE
INVOICE_TYPES = {
    "sale": "vente",
    "purchase": "bordereau d'achat"
}

# Templates FNE
TEMPLATES = ["B2B", "B2C", "B2G", "B2F"]

# Méthodes de paiement FNE
PAYMENT_METHODS = {
    "cash": "Espèces",
    "card": "Carte bancaire",
    "check": "Chèque",
    "mobile-money": "Mobile Money",
    "transfer": "Virement bancaire",
    "deferred": "À terme"
}

# Types de TVA FNE
TAX_TYPES = {
    "TVA": "TVA normal - 18%",
    "TVAB": "TVA réduit - 9%",
    "TVAC": "TVA exo.conv - 0%",
    "TVAD": "TVA exo.leg - 0% (TEE et RME)"
}

# Taux de TVA
TAX_RATES = {
    "TVA": 18.0,
    "TVAB": 9.0,
    "TVAC": 0.0,
    "TVAD": 0.0
}

# Devises acceptées pour B2F
FOREIGN_CURRENCIES = {
    "XOF": "Franc CFA",
    "USD": "Dollar Américain",
    "EUR": "Euro",
    "JPY": "Yen Japonais",
    "CAD": "Dollar Canadien",
    "GBP": "Livre Sterling Britannique",
    "AUD": "Dollar Australien",
    "CNH": "Yuan Chinois",
    "CHF": "Franc Suisse",
    "HKD": "Dollar Hong Kong",
    "NZD": "Dollar Néo-Zélandais"
}

# Statuts de facture
FACTURE_STATUS = {
    "BROUILLON": "Facture créée, non envoyée à FNE",
    "ENVOYÉE": "En cours de traitement par FNE",
    "CERTIFIÉE": "Certifiée par la DGI",
    "REJETÉE": "Rejetée par la DGI"
}

# Codes d'erreur API FNE
FNE_ERROR_CODES = {
    400: "Erreur dans la requête",
    401: "Erreur d'authentification",
    500: "Endpoint non disponible"
}