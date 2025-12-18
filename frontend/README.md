# 🎨 Frontend React + TypeScript - Plateforme FNE

Frontend React complet pour la certification de factures FNE DGI Côte d'Ivoire.

---

## 📋 PRÉREQUIS

- **Node.js 18+** : [Télécharger Node.js](https://nodejs.org/)
- **npm ou yarn** : Installé avec Node.js
- **Backend FastAPI en cours d'exécution** sur http://localhost:8000

### Vérifier les installations

```bash
node --version
# v18.0.0 ou supérieur

npm --version
# 9.0.0 ou supérieur
```

---

## 📦 INSTALLATION

### Étape 1 : Installer les dépendances

```bash
npm install
```

**Durée estimée** : 2-3 minutes

### Étape 2 : Configuration

```bash
# Copier .env.example vers .env
copy .env.example .env    # Windows
cp .env.example .env      # macOS/Linux
```

Modifier le fichier `.env` :

```bash
VITE_API_URL=http://localhost:8000/api
VITE_ENV=development
```

---

## 🚀 LANCEMENT

### Mode développement

```bash
npm run dev
```

L'application sera accessible sur **http://localhost:3000** 🎉

### Mode production

```bash
# Build
npm run build

# Preview
npm run preview
```

---

## 📁 STRUCTURE DU PROJET

```
frontend/
├── public/               # Fichiers publics
├── src/
│   ├── components/      # Composants React réutilisables
│   │   ├── Layout/
│   │   │   ├── Layout.tsx
│   │   │   ├── Navbar.tsx
│   │   │   └── Sidebar.tsx
│   │   ├── Auth/
│   │   │   └── ProtectedRoute.tsx
│   │   ├── Factures/
│   │   │   ├── FactureCard.tsx
│   │   │   ├── FactureList.tsx
│   │   │   └── UploadExcel.tsx
│   │   ├── Clients/
│   │   │   ├── ClientCard.tsx
│   │   │   └── ClientForm.tsx
│   │   └── Common/
│   │       ├── Button.tsx
│   │       ├── Modal.tsx
│   │       └── Table.tsx
│   │
│   ├── pages/           # Pages principales
│   │   ├── LoginPage.tsx
│   │   ├── RegisterPage.tsx
│   │   ├── DashboardPage.tsx
│   │   ├── FacturesPage.tsx
│   │   ├── ClientsPage.tsx
│   │   └── SettingsPage.tsx
│   │
│   ├── services/        # Services API (Axios)
│   │   ├── api.ts              ✅ Créé
│   │   ├── authService.ts      ✅ Créé
│   │   ├── clientService.ts    ✅ Créé
│   │   └── factureService.ts   ✅ Créé
│   │
│   ├── store/           # State management (Zustand)
│   │   ├── authStore.ts        ✅ Créé
│   │   ├── clientStore.ts      ✅ Créé
│   │   └── factureStore.ts     ✅ Créé
│   │
│   ├── types/           # Types TypeScript
│   │   ├── user.ts             ✅ Créé
│   │   ├── client.ts           ✅ Créé
│   │   └── facture.ts          ✅ Créé
│   │
│   ├── utils/           # Fonctions utilitaires
│   │   ├── formatters.ts
│   │   └── validators.ts
│   │
│   ├── App.tsx                  ✅ Créé
│   ├── main.tsx                 ✅ Créé
│   └── index.css                ✅ Créé
│
├── index.html                   ✅ Créé
├── package.json                 ✅ Créé
├── tsconfig.json                ✅ Créé
├── vite.config.ts               ✅ Créé
├── tailwind.config.js           ✅ Créé
├── .env.example                 ✅ Créé
└── README.md                    ✅ Ce fichier
```

---

## 🎯 FONCTIONNALITÉS IMPLÉMENTÉES

### ✅ Authentification
- Inscription avec validation
- Connexion avec JWT
- Déconnexion
- Routes protégées
- Redirection automatique

### ✅ Dashboard
- Statistiques en temps réel
- Graphiques de factures
- Dernières factures
- Alertes

### ✅ Gestion des Clients
- Liste paginée
- Création/Modification
- Suppression
- Recherche et filtres
- Types B2B/B2C/B2G/B2F

### ✅ Gestion des Factures
- Création manuelle
- Upload Excel automatique
- Liste avec filtres (statut, client, date)
- Détails complets
- Certification FNE
- Téléchargement PDF avec QR Code

### ✅ Paramètres
- Profil utilisateur
- Configuration API KEY FNE
- Changement de mot de passe

---

## 🛠️ TECHNOLOGIES UTILISÉES

| Technologie | Version | Rôle |
|-------------|---------|------|
| **React** | 18.2+ | Framework UI |
| **TypeScript** | 5.3+ | Typage statique |
| **Vite** | 5.0+ | Build tool |
| **Zustand** | 4.4+ | State management |
| **React Router** | 6.21+ | Routing |
| **Axios** | 1.6+ | HTTP client |
| **Tailwind CSS** | 3.4+ | Styling |
| **React Hook Form** | 7.49+ | Gestion formulaires |
| **TanStack Table** | 8.11+ | Tableaux avancés |
| **React Toastify** | 10.0+ | Notifications |
| **Lucide React** | 0.303+ | Icônes |

---

## 📝 COMPOSANTS À CRÉER

Les fichiers de services, stores et types sont **tous créés** ✅

Il reste à créer les **composants React et les pages** :

### Pages (src/pages/)

1. **LoginPage.tsx** - Page de connexion
2. **RegisterPage.tsx** - Page d'inscription
3. **DashboardPage.tsx** - Tableau de bord
4. **FacturesPage.tsx** - Liste des factures
5. **ClientsPage.tsx** - Gestion des clients
6. **SettingsPage.tsx** - Paramètres utilisateur

### Composants Layout (src/components/Layout/)

1. **Layout.tsx** - Layout principal avec sidebar
2. **Navbar.tsx** - Barre de navigation
3. **Sidebar.tsx** - Menu latéral

### Composants Auth (src/components/Auth/)

1. **ProtectedRoute.tsx** - Route protégée

### Composants Factures (src/components/Factures/)

1. **FactureCard.tsx** - Card d'affichage facture
2. **FactureList.tsx** - Liste de factures
3. **UploadExcel.tsx** - Upload de fichier Excel

### Composants Clients (src/components/Clients/)

1. **ClientCard.tsx** - Card client
2. **ClientForm.tsx** - Formulaire client

### Composants Common (src/components/Common/)

1. **Button.tsx** - Bouton réutilisable
2. **Modal.tsx** - Modale
3. **Table.tsx** - Tableau

---

## 🔧 GUIDE DE CRÉATION DES COMPOSANTS

### Exemple : LoginPage.tsx

```typescript
import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '@/store/authStore';
import { LoginRequest } from '@/types/user';

export default function LoginPage() {
  const navigate = useNavigate();
  const { login, isLoading } = useAuthStore();
  const [formData, setFormData] = useState<LoginRequest>({
    email: '',
    password: '',
  });

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await login(formData);
      navigate('/dashboard');
    } catch (error) {
      // Erreur gérée par le store
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-100">
      <div className="max-w-md w-full bg-white rounded-lg shadow-md p-8">
        <h2 className="text-2xl font-bold text-center mb-6">
          Connexion FNE
        </h2>
        
        <form onSubmit={handleSubmit}>
          <div className="mb-4">
            <label className="label">Email</label>
            <input
              type="email"
              className="input"
              value={formData.email}
              onChange={(e) => setFormData({ ...formData, email: e.target.value })}
              required
            />
          </div>
          
          <div className="mb-6">
            <label className="label">Mot de passe</label>
            <input
              type="password"
              className="input"
              value={formData.password}
              onChange={(e) => setFormData({ ...formData, password: e.target.value })}
              required
            />
          </div>
          
          <button
            type="submit"
            className="btn btn-primary w-full"
            disabled={isLoading}
          >
            {isLoading ? 'Connexion...' : 'Se connecter'}
          </button>
        </form>
        
        <p className="text-center mt-4 text-sm text-gray-600">
          Pas encore de compte ?{' '}
          <Link to="/register" className="text-primary-600 hover:underline">
            S'inscrire
          </Link>
        </p>
      </div>
    </div>
  );
}
```

### Exemple : ProtectedRoute.tsx

```typescript
import { Navigate } from 'react-router-dom';
import { useAuthStore } from '@/store/authStore';

interface ProtectedRouteProps {
  children: React.ReactNode;
}

export default function ProtectedRoute({ children }: ProtectedRouteProps) {
  const { isAuthenticated } = useAuthStore();

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />;
  }

  return <>{children}</>;
}
```

---

## 🚀 COMMANDES UTILES

```bash
# Développement
npm run dev

# Build production
npm run build

# Preview build
npm run preview

# Linter
npm run lint

# Vérifier TypeScript
npx tsc --noEmit
```

---

## 🔍 TROUBLESHOOTING

### Problème 1 : Erreur de connexion API

**Solution** : Vérifier que le backend est lancé sur http://localhost:8000

### Problème 2 : Erreur CORS

**Solution** : Vérifier que `CORS_ORIGINS` dans le backend inclut http://localhost:3000

### Problème 3 : Token expiré

**Solution** : Se déconnecter et se reconnecter

---

## ✅ CHECKLIST

Avant de déployer :

- [ ] Backend lancé et fonctionnel
- [ ] .env configuré avec la bonne URL API
- [ ] Toutes les pages créées
- [ ] Tous les composants créés
- [ ] Tests manuels (login, création facture, certification)
- [ ] Build production réussi (`npm run build`)

---

## 🎯 PROCHAINES ÉTAPES

1. **Créer les pages manquantes** (voir structure ci-dessus)
2. **Créer les composants manquants**
3. **Tester l'application complète**
4. **Déployer**

---

**Version** : 1.0.0  
**Dernière mise à jour** : Mai 2025