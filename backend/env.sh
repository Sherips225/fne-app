# ============================================================================
# CONFIGURATION APPLICATION FNE - ENVIRONNEMENT
# Copier ce fichier en .env et remplir les valeurs
# ============================================================================

# ==================== APPLICATION ====================
APP_NAME="FNE Certification Platform"
APP_VERSION="1.0.0"
ENVIRONMENT="development"  # development, production
DEBUG=True

# ==================== SERVEUR ====================
HOST="0.0.0.0"
PORT=8000

# ==================== BASE DE DONNÉES ====================
DATABASE_URL="postgresql://username:password@localhost:5432/fne_db"
# Exemple production: postgresql://user:pass@host:5432/dbname

# ==================== SÉCURITÉ ====================
# Générer avec: openssl rand -hex 32
SECRET_KEY="votre_secret_key_super_securisee_32_caracteres_minimum"
ALGORITHM="HS256"
ACCESS_TOKEN_EXPIRE_MINUTES=1440  # 24 heures

# Clé de chiffrement pour API KEY FNE (AES-256)
# Générer avec: python -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())"
ENCRYPTION_KEY="votre_cle_chiffrement_fernet"

# ==================== API FNE DGI ====================
# Environnement TEST
FNE_TEST_URL="http://54.247.95.108/ws"
FNE_TEST_VERIFICATION_URL="http://54.247.95.108/fr/verification"

# Environnement PRODUCTION (fourni par DGI après validation)
FNE_PROD_URL=""
FNE_PROD_VERIFICATION_URL=""

# ==================== CORS ====================
CORS_ORIGINS="http://localhost:3000,http://localhost:5173"
# En production: https://votredomaine.com

# ==================== FICHIERS ====================
UPLOAD_DIR="./uploads"
PDF_DIR="./pdfs"
MAX_UPLOAD_SIZE_MB=10

# ==================== EMAIL (optionnel) ====================
SMTP_HOST="smtp.gmail.com"
SMTP_PORT=587
SMTP_USER="votre-email@gmail.com"
SMTP_PASSWORD="votre-mot-de-passe-app"
EMAILS_FROM_EMAIL="noreply@votredomaine.ci"
EMAILS_FROM_NAME="FNE Platform"

# ==================== LOGS ====================
LOG_LEVEL="INFO"  # DEBUG, INFO, WARNING, ERROR
LOG_FILE="logs/app.log"

# ==================== RATE LIMITING ====================
RATE_LIMIT_ENABLED=True
RATE_LIMIT_REQUESTS=100
RATE_LIMIT_PERIOD=60  # secondes