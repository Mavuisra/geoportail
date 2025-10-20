# GeoPortail - Système de Gestion d'Assainissement Urbain

## 📋 Description

GeoPortail est une plateforme web de gestion des déchets et de l'assainissement urbain, spécialement conçue pour la ville de Kinshasa en République Démocratique du Congo. Le système permet de gérer les collectes, suivre les véhicules, signaler les anomalies et visualiser les données sur une carte interactive.

## 🚀 Fonctionnalités Implémentées

### 🗺️ Cartographie Interactive
- **Carte Leaflet** avec géolocalisation
- **Points de collecte** géolocalisés
- **Suivi des véhicules** en temps réel
- **Signalement d'anomalies** avec géolocalisation
- **Zones d'intervention** par commune

### 👥 Gestion des Utilisateurs
- **Système de rôles** : Administrateur, Superviseur, Agent, Partenaire, Visiteur
- **Authentification sécurisée** avec tokens
- **Gestion des permissions** par rôle

### 🚛 Gestion des Véhicules
- **Flotte de véhicules** (camions, tricycles, pick-ups)
- **Suivi GPS** des positions
- **Assignation des conducteurs**
- **Statut de connexion** des véhicules

### 📋 Missions et Collectes
- **Planification des missions** de collecte
- **Enregistrement des collectes** avec photos
- **Signalement d'anomalies**
- **Statistiques de performance**

### 📊 Tableau de Bord
- **Statistiques en temps réel**
- **Graphiques** de performance
- **Missions récentes**
- **Anomalies ouvertes**

## 🛠️ Technologies Utilisées

### Backend
- **Django 4.2** - Framework web Python
- **Django REST Framework** - API REST
- **SQLite** - Base de données (développement)
- **Django Channels** - WebSockets pour temps réel

### Frontend
- **Bootstrap 5** - Framework CSS
- **Leaflet** - Cartographie interactive
- **Font Awesome** - Icônes
- **Chart.js** - Graphiques
- **JavaScript ES6+** - Interactivité

## 📦 Installation

### Prérequis
- Python 3.8+
- pip (gestionnaire de paquets Python)

### 1. Cloner le projet
```bash
git clone https://github.com/votre-repo/geoportail.git
cd geoportail
```

### 2. Créer un environnement virtuel
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Installer les dépendances
```bash
pip install -r requirements.txt
```

### 4. Migrations et données initiales
```bash
python manage.py makemigrations
python manage.py migrate
python manage.py createsuperuser
```

### 5. Lancer le serveur
```bash
python manage.py runserver
```

L'application sera accessible sur `http://localhost:8000`

## 🗂️ Structure du Projet

```
geoportail/
├── geoportail/          # Configuration Django
│   ├── settings.py      # Paramètres
│   ├── urls.py         # URLs principales
│   └── wsgi.py         # Configuration WSGI
├── mygeo/              # Application principale
│   ├── models.py       # Modèles de données
│   ├── views.py        # Vues et API
│   ├── serializers.py  # Sérialiseurs REST
│   ├── admin.py        # Interface d'administration
│   ├── forms.py        # Formulaires
│   ├── templates/      # Templates HTML
│   └── static/         # Fichiers statiques
├── staticfiles/        # Fichiers statiques collectés
└── requirements.txt    # Dépendances Python
```

## 🔧 Configuration

### Base de Données
Le projet utilise SQLite pour le développement. Pour la production, vous pouvez configurer PostgreSQL avec PostGIS dans `settings.py`.

### Géolocalisation
- **Centre par défaut** : Kinshasa (-4.4419, 15.2663)
- **Zoom par défaut** : 10
- **Projection** : WGS84 (EPSG:4326)

### API REST
- **Base URL** : `/api/`
- **Authentification** : Token ou Session
- **Format** : JSON
- **Pagination** : 20 éléments par page

## 📱 Pages Disponibles

### Interface Web
- `/` - Tableau de bord principal
- `/map/` - Carte interactive
- `/missions/` - Liste des missions
- `/vehicle-tracking/` - Suivi des véhicules

### API Endpoints

#### Authentification
- `POST /api/auth/token/` - Obtenir un token d'authentification

#### Utilisateurs
- `GET /api/users/` - Liste des utilisateurs
- `POST /api/users/` - Créer un utilisateur
- `GET /api/users/{id}/` - Détails d'un utilisateur

#### Missions
- `GET /api/missions/` - Liste des missions
- `POST /api/missions/` - Créer une mission
- `POST /api/missions/{id}/start/` - Démarrer une mission
- `POST /api/missions/{id}/complete/` - Terminer une mission

#### Véhicules
- `GET /api/vehicles/` - Liste des véhicules
- `POST /api/vehicles/{id}/update_position/` - Mettre à jour la position
- `GET /api/vehicles/{id}/positions/` - Historique des positions

#### Collectes
- `GET /api/collectes/` - Liste des collectes
- `POST /api/collectes/` - Enregistrer une collecte
- `GET /api/collectes/stats/` - Statistiques des collectes

#### Anomalies
- `GET /api/anomalies/` - Liste des anomalies
- `POST /api/anomalies/` - Signaler une anomalie

## 🧪 Tests

```bash
# Lancer tous les tests
python manage.py test

# Vérifier la configuration
python manage.py check
```

## 🚀 Déploiement

### Configuration pour la production
1. Modifier `DEBUG = False` dans `settings.py`
2. Configurer une base de données PostgreSQL
3. Configurer les variables d'environnement
4. Collecter les fichiers statiques : `python manage.py collectstatic`

### Variables d'environnement
```env
SECRET_KEY=votre-clé-secrète
DEBUG=False
DATABASE_URL=postgresql://user:password@localhost:5432/geoportail_db
```

## 📊 Modèles de Données

### Utilisateurs
- **User** : Utilisateurs avec rôles (Admin, Superviseur, Agent, Partenaire, Visiteur)

### Géographie
- **Commune** : Communes de Kinshasa
- **ZoneIntervention** : Zones d'intervention
- **PointCollecte** : Points de collecte des déchets
- **ZoneInondable** : Zones à risque d'inondation
- **Decharge** : Décharges légales/illégales

### Véhicules
- **Vehicle** : Véhicules de la flotte
- **VehiclePosition** : Positions GPS des véhicules
- **VehicleTracking** : Suivi en temps réel

### Missions
- **Mission** : Missions planifiées
- **Collecte** : Collectes de déchets
- **Anomalie** : Signalements d'anomalies

### Rapports
- **Rapport** : Rapports générés
- **AuditLog** : Journal d'audit

## 🤝 Contribution

1. Fork le projet
2. Créer une branche feature (`git checkout -b feature/nouvelle-fonctionnalite`)
3. Commit les changements (`git commit -am 'Ajouter nouvelle fonctionnalité'`)
4. Push vers la branche (`git push origin feature/nouvelle-fonctionnalite`)
5. Créer une Pull Request

## 📄 Licence

Ce projet est sous licence MIT.

## 📞 Support

- **Email** : support@geoportail.cd
- **Issues** : https://github.com/votre-repo/geoportail/issues

---

**GeoPortail** - Gestion intelligente de l'assainissement urbain à Kinshasa 🇨🇩