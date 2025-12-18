# 🚀 Backend FastAPI - Plateforme de Certification FNE

Backend complet pour la certification automatique des factures via l'API FNE de la DGI Côte d'Ivoire.

---

## 📋 TABLE DES MATIÈRES

1. [Prérequis](#prérequis)
2. [Installation](#installation)
3. [Configuration](#configuration)
4. [Lancement](#lancement)
5. [Utilisation](#utilisation)
6. [Documentation API](#documentation-api)
7. [Troubleshooting](#troubleshooting)

---

## ✅ PRÉREQUIS

### Logiciels requis

- **Python 3.11+** : [Télécharger Python](https://www.python.org/downloads/)
- **PostgreSQL 15+** : [Télécharger PostgreSQL](https://www.postgresql.org/download/)
- **Git** (optionnel) : [Télécharger Git](https://git-scm.com/)

### Vérifier les installations

```bash
python --version
# Python 3.11.0 ou supérieur

psql --version
# psql (PostgreSQL) 15.0 ou supérieur
```

---

## 📦 INSTALLATION

### Étape 1 : Créer l'environnement virtuel

```bash
# Créer un environnement virtuel Python
python -m venv venv

# Activer l'environnement virtuel
# Windows:
venv\Scripts\activate

# macOS/Linux:
source venv/bin/activate
```

### Étape 2 : Installer les dépendances

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Durée estimée** : 2-3 minutes

### Étape 3 : Créer la base de données PostgreSQL

#### Option A : Via pgAdmin (interface graphique)

1. Ouvrir **pgAdmin**
2. Créer une nouvelle base de données :
   - Nom : `fne_db`
   - Propriétaire : `postgres` (ou votre utilisateur)

#### Option B : Via ligne de commande

```bash
# Se connecter à PostgreSQL
psql -U postgres

# Créer la base de données
CREATE DATABASE fne_db;

# Créer un utilisateur (optionnel)
CREATE USER fne_user WITH PASSWORD 'votre_mot_de_passe';
GRANT ALL PRIVILEGES ON DATABASE fne_db TO fne_user;

# Quitter
\q
```

---

## ⚙️ CONFIGURATION

### Étape 1 : Copier le fichier d'environnement

```bash
# Copier .env.example vers .env
copy .env.example .env    # Windows
cp .env.example .env      # macOS/Linux
```

### Étape 2 : Modifier le fichier `.env`

Ouvrir `.env` avec un éditeur de texte et configurer :

```bash
# ==================== BASE DE DONNÉES ====================
DATABASE_URL="postgresql://postgres:votre_mot_de_passe@localhost:5432/fne_db"

# ==================== SÉCURITÉ ====================
# Générer une clé secrète (exécuter dans Python):
# >>> import secrets
# >>> secrets.token_hex(32)
SECRET_KEY="votre_cle_secrete_generee_ici"

# Générer une clé de chiffrement (exécuter dans Python):
# >>> from cryptography.fernet import Fernet
# >>> Fernet.generate_key().decode()
ENCRYPTION_KEY="votre_cle_chiffrement_fernet_ici"

# ==================== API FNE DGI ====================
FNE_TEST_URL="http://54.247.95.108/ws"
FNE_TEST_VERIFICATION_URL="http://54.247.95.108/fr/verification"
FNE_PROD_URL=""  # À remplir après validation DGI
FNE_PROD_VERIFICATION_URL=""

# ==================== CORS ====================
CORS_ORIGINS="http://localhost:3000,http://localhost:5173"
```

### Étape 3 : Générer les clés de sécurité

```bash
# Lancer Python
python

# Dans le terminal Python:
>>> import secrets
>>> secrets.token_hex(32)
'votre_cle_secrete_32_caracteres'

>>> from cryptography.fernet import Fernet
>>> Fernet.generate_key().decode()
'votre_cle_fernet'

>>> exit()
```

Copier ces clés dans le fichier `.env`.

---

## 🚀 LANCEMENT

### Étape 1 : Initialiser la base de données

```bash
# Activer l'environnement virtuel si ce n'est pas déjà fait
venv\Scripts\activate  # Windows
source venv/bin/activate  # macOS/Linux

# Lancer Python
python

# Dans le terminal Python:
>>> from app.database import init_db
>>> init_db()
✅ Base de données initialisée

>>> exit()
```

### Étape 2 : Lancer le serveur

```bash
# Lancer avec uvicorn
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Sortie attendue** :

```
🚀 Démarrage de FNE Certification Platform v1.0.0
📊 Environnement: development
🌐 CORS origins: ['http://localhost:3000', 'http://localhost:5173']
✅ Base de données initialisée
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [12345] using StatReload
INFO:     Started server process [12346]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

Le backend est maintenant accessible sur **http://localhost:8000** ! 🎉

---

## 📚 UTILISATION

### 1. Accéder à la documentation API

Ouvrir un navigateur et aller sur :

- **Swagger UI** : http://localhost:8000/api/docs
- **ReDoc** : http://localhost:8000/api/redoc

### 2. Tester avec Postman

#### Inscription

```http
POST http://localhost:8000/api/auth/register
Content-Type: application/json

{
  "email": "test@example.ci",
  "password": "Password123",
  "full_name": "Test User",
  "company_name": "Test Company",
  "company_ncc": "1234567A"
}
```

#### Connexion

```http
POST http://localhost:8000/api/auth/login
Content-Type: application/json

{
  "email": "test@example.ci",
  "password": "Password123"
}
```

**Réponse** :

```json
{
  "user": {...},
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer"
}
```

#### Utiliser le token JWT

Pour toutes les requêtes protégées, ajouter le header :

```
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

---

## 📖 DOCUMENTATION API

### Endpoints disponibles

#### **🔐 Authentification** (`/api/auth`)

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/register` | Inscription |
| POST | `/login` | Connexion |
| POST | `/logout` | Déconnexion |

#### **👤 Utilisateurs** (`/api/users`)

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/me` | Profil utilisateur |
| PUT | `/me` | Modifier profil |
| PUT | `/me/api-key-fne` | Configurer API KEY FNE |
| POST | `/me/change-password` | Changer mot de passe |

#### **👥 Clients** (`/api/clients`)

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/` | Créer un client |
| GET | `/` | Liste des clients |
| GET | `/{client_id}` | Détails client |
| PUT | `/{client_id}` | Modifier client |
| DELETE | `/{client_id}` | Supprimer client |

#### **📄 Factures** (`/api/factures`)

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/` | Créer une facture |
| GET | `/` | Liste des factures |
| GET | `/{facture_id}` | Détails facture |
| PUT | `/{facture_id}` | Modifier facture |
| DELETE | `/{facture_id}` | Supprimer facture |
| POST | `/upload-excel` | Upload Excel |
| GET | `/{facture_id}/download-pdf` | Télécharger PDF |

#### **✅ Certification FNE** (`/api/fne`)

| Méthode | Endpoint | Description |
|---------|----------|-------------|
| POST | `/certify/{facture_id}` | Certifier une facture |
| POST | `/avoir/{facture_id}` | Créer un avoir |
| GET | `/verify/{fne_reference}` | Vérifier une facture |

---

## 🔧 TROUBLESHOOTING

### Problème 1 : Erreur de connexion PostgreSQL

**Erreur** :

```
sqlalchemy.exc.OperationalError: could not connect to server
```

**Solution** :

1. Vérifier que PostgreSQL est démarré
2. Vérifier le `DATABASE_URL` dans `.env`
3. Tester la connexion :

```bash
psql -U postgres -h localhost -d fne_db
```

### Problème 2 : Module non trouvé

**Erreur** :

```
ModuleNotFoundError: No module named 'fastapi'
```

**Solution** :

```bash
# Activer l'environnement virtuel
venv\Scripts\activate

# Réinstaller les dépendances
pip install -r requirements.txt
```

### Problème 3 : Port déjà utilisé

**Erreur** :

```
OSError: [Errno 48] Address already in use
```

**Solution** :

```bash
# Windows: Trouver le processus
netstat -ano | findstr :8000
taskkill /PID <PID> /F

# macOS/Linux:
lsof -ti:8000 | xargs kill -9

# Ou utiliser un autre port
uvicorn app.main:app --port 8001
```

### Problème 4 : Erreur API KEY FNE

**Erreur** :

```
detail: "Vous devez configurer votre API KEY FNE"
```

**Solution** :

1. Se connecter à l'application
2. Aller sur `/api/users/me/api-key-fne`
3. Envoyer :

```json
{
  "api_key_fne": "votre_cle_api_fne_dgi",
  "fne_environment": "test"
}
```

---

## 📞 SUPPORT

Pour toute question :

- **Email** : support.fne@dgi.gouv.ci
- **Documentation DGI** : Consulter le PDF fourni
- **Logs** : Consulter `logs/app.log`

---

## ✅ CHECKLIST DE VÉRIFICATION

Avant de passer au frontend, vérifier :

- [ ] PostgreSQL est installé et démarré
- [ ] Base de données `fne_db` créée
- [ ] Fichier `.env` configuré avec les bonnes valeurs
- [ ] Clés SECRET_KEY et ENCRYPTION_KEY générées
- [ ] Environnement virtuel activé
- [ ] Dépendances installées (`pip install -r requirements.txt`)
- [ ] Base de données initialisée (`init_db()`)
- [ ] Serveur démarre sans erreur
- [ ] Documentation accessible sur http://localhost:8000/api/docs
- [ ] Test d'inscription/connexion fonctionne

**Si tous les points sont ✅, le backend est prêt !**

---

## 🎯 PROCHAINE ÉTAPE

Une fois le backend validé, passer à :

**ÉTAPE 4 : Frontend React + TypeScript**

Le frontend se connectera à ce backend via les endpoints REST documentés ci-dessus.

---

**Version** : 1.0.0  
**Dernière mise à jour** : Mai 2025  
**Auteur** : Architecture FNE DGI Côte d'Ivoire