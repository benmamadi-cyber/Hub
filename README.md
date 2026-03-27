# 📦 Stock & Clients Manager

Application web de gestion des stocks et clients à distance.

## Stack technique
- **Frontend** : Vue.js 3 + Vite + Chart.js
- **Backend** : FastAPI (Python) + SQLAlchemy
- **Base de données** : SQLite
- **Auth** : JWT (JSON Web Tokens)

## Fonctionnalités
- 🔐 Authentification avec rôles (admin / vendeur)
- 📊 Tableau de bord avec KPIs et graphiques en temps réel
- 📦 Gestion complète de l'inventaire (CRUD + alertes stock faible)
- 👥 Gestion des clients avec historique des commandes
- 🛒 Création et suivi des commandes
- 🔐 Gestion des utilisateurs (admin uniquement)

## Lancement rapide

### Avec Docker Compose
```bash
docker-compose up --build
```
- Frontend : http://localhost:5173
- API Docs : http://localhost:8000/docs

### Sans Docker

**Backend :**
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

**Frontend :**
```bash
cd frontend
npm install
npm run dev
```

## Connexion démo
| Champ | Valeur |
|-------|--------|
| Utilisateur | `admin` |
| Mot de passe | `admin123` |

## Structure du projet
```
├── backend/
│   ├── main.py           # Point d'entrée FastAPI
│   ├── models.py         # Modèles SQLAlchemy
│   ├── schemas.py        # Schémas Pydantic
│   ├── auth.py           # JWT Authentication
│   ├── database.py       # Connexion SQLite
│   └── routers/
│       ├── auth.py       # Endpoints auth
│       ├── products.py   # Endpoints inventaire
│       ├── clients.py    # Endpoints clients
│       ├── orders.py     # Endpoints commandes
│       └── dashboard.py  # Endpoints statistiques
└── frontend/
    └── src/
        ├── views/        # Pages (Login, Dashboard, Inventory, Clients, Orders, Users)
        ├── components/   # Composants réutilisables (AppLayout)
        ├── store/        # Pinia store (auth)
        └── api.js        # Client Axios
```
