# 🚀 Frontend Vue.js - Guide de Démarrage

## ✅ Ce qui a été créé

### Structure du projet:
```
FRONTEND/
├── src/
│   ├── api/
│   │   ├── axios.js          # Configuration Axios + interceptors
│   │   └── auth.js           # API authentication endpoints
│   ├── stores/
│   │   └── auth.js           # Pinia store pour authentication
│   ├── views/
│   │   ├── LoginPage.vue     # Page de connexion
│   │   ├── SignupPage.vue    # Page d'inscription
│   │   └── Dashboard.vue     # Page tableau de bord
│   ├── router/
│   │   └── index.js          # Vue Router + Navigation Guards
│   ├── App.vue               # Composant principal
│   ├── main.js               # Point d'entrée
│   └── style.css             # Styles globaux
├── package.json
├── vite.config.js
└── index.html
```

## 🎯 Fonctionnalités implémentées

### 1. Authentication complète
- ✅ Login avec email/password
- ✅ Signup avec nom/prénom/email/password
- ✅ JWT Token stocké dans localStorage
- ✅ Logout qui nettoie le token

### 2. Axios Configuration
- ✅ BaseURL: `http://127.0.0.1:5000`
- ✅ Request interceptor: ajoute automatiquement le token Bearer
- ✅ Response interceptor: gère les erreurs 401 (redirect vers login)

### 3. Router Guards
- ✅ Routes protégées nécessitant authentication (`/dashboard`)
- ✅ Routes guest uniquement (`/login`, `/signup`)
- ✅ Redirect automatique selon le statut de connexion

### 4. Pinia Store
- ✅ Gestion centralisée de l'état authentication
- ✅ Actions: login, signup, logout, fetchMyRole
- ✅ Getters: isAuthenticated
- ✅ State: token, user, role, loading, error

## 🚀 Démarrage

### Terminal 1 - Backend (Flask):
```bash
cd BACKEND
source .venv/bin/activate  # ou: .venv/Scripts/activate sur Windows
python app.py
```
Backend sera accessible sur: `http://127.0.0.1:5000`

### Terminal 2 - Frontend (Vue):
```bash
cd FRONTEND
npm run dev
```
Frontend sera accessible sur: `http://localhost:5173`

## 🧪 Test du flux d'authentication

### 1. Créer un compte:
- Ouvrir: `http://localhost:5173`
- Cliquer sur "S'inscrire"
- Remplir: nom, prénom, email, password
- Cliquer "S'inscrire"
- Message de succès → redirect automatique vers `/login`

### 2. Se connecter:
- Entrer email et password
- Cliquer "Se connecter"
- Si OK → redirect vers `/dashboard`
- Si erreur → message d'erreur affiché

### 3. Dashboard:
- Affiche les informations utilisateur (ID, rôle)
- Bouton "Déconnexion" qui nettoie le token et redirect vers `/login`

### 4. Test des guards:
- Si non connecté et tente d'accéder `/dashboard` → redirect vers `/login`
- Si déjà connecté et tente d'accéder `/login` → redirect vers `/dashboard`

## 📡 Endpoints Backend utilisés

- `POST /auth/signup` - Inscription
- `POST /auth/login` - Connexion (retourne JWT)
- `GET /roles/me` - Récupère le rôle de l'utilisateur connecté

## 🔐 Sécurité

- JWT token stocké dans localStorage
- Token automatiquement ajouté aux requêtes via interceptor
- Expiration automatique du token (8h par défaut)
- Redirect automatique si token invalide/expiré

## 📝 Prochaines étapes

Une fois le login fonctionnel, on pourra ajouter:
1. Page Projets (liste, création, modification)
2. Page Activités (par projet)
3. Page Actions (transactions ENTREE/SORTIE)
4. Page Demandes Ressources (workflow PENDING/APPROVED/REJECTED)
5. Page Rapports (overview, détails par projet)

## 🛠️ Debugging

Si le frontend ne se connecte pas au backend:
1. Vérifier que le backend tourne sur port 5000
2. Vérifier CORS activé dans backend (déjà fait dans `app.py`)
3. Ouvrir Developer Console (F12) pour voir les erreurs réseau
4. Vérifier que l'email/password existe dans la base de données

## 💡 Notes importantes

- Le backend utilise MySQL (configuration dans `.env`)
- Le frontend est configuré pour communiquer avec `127.0.0.1:5000`
- Si besoin de changer le port backend, modifier `src/api/axios.js`
- Les styles sont modernes avec gradient violet (personnalisable dans les `.vue`)
