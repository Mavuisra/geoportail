# GeoPortail API - Guide d'Utilisation

## 📋 Description

Ce guide présente l'utilisation de l'API REST de GeoPortail pour la gestion des déchets et de l'assainissement urbain. L'API permet d'interagir avec toutes les fonctionnalités du système via des requêtes HTTP.

## 🔗 Base URL

```
http://localhost:8000/api/
```

## 🔐 Authentification

L'API utilise l'authentification par token. Pour obtenir un token :

### Obtenir un token d'authentification
```http
POST /api/auth/token/
Content-Type: application/json

{
    "username": "votre_username",
    "password": "votre_password"
}
```

**Réponse :**
```json
{
    "token": "9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b"
}
```

### Utiliser le token
Incluez le token dans l'en-tête `Authorization` :
```http
Authorization: Token 9944b09199c62bcf9418ad846dd0e4bbdfc6ee4b
```

## 👥 Gestion des Utilisateurs

### Lister tous les utilisateurs
```http
GET /api/users/
Authorization: Token votre_token
```

### Créer un utilisateur
```http
POST /api/users/
Authorization: Token votre_token
Content-Type: application/json

{
    "username": "nouvel_agent",
    "email": "agent@example.com",
    "password": "motdepasse123",
    "role": "AGENT",
    "phone": "+243123456789",
    "organization": "Brigade de collecte"
}
```

### Récupérer un utilisateur spécifique
```http
GET /api/users/{id}/
Authorization: Token votre_token
```

### Mettre à jour un utilisateur
```http
PUT /api/users/{id}/
Authorization: Token votre_token
Content-Type: application/json

{
    "phone": "+243987654321",
    "organization": "Nouvelle organisation"
}
```

## 🏘️ Communes et Zones

### Lister les communes
```http
GET /api/communes/
```

### Lister les zones d'intervention
```http
GET /api/zones/
Authorization: Token votre_token
```

### Créer une zone d'intervention
```http
POST /api/zones/
Authorization: Token votre_token
Content-Type: application/json

{
    "name": "Zone Centre",
    "commune": 1,
    "description": "Zone d'intervention du centre-ville"
}
```

## 📍 Points de Collecte

### Lister les points de collecte
```http
GET /api/points-collecte/
Authorization: Token votre_token
```

### Créer un point de collecte
```http
POST /api/points-collecte/
Authorization: Token votre_token
Content-Type: application/json

{
    "code": "PC001",
    "name": "Point Collecte Marché Central",
    "latitude": -4.4419,
    "longitude": 15.2663,
    "commune": 1,
    "type_dechet": "MIXTE",
    "capacity_kg": 1000.0
}
```

### Rechercher des points proches
```http
GET /api/points-collecte/nearby/?lat=-4.4419&lng=15.2663&radius=1000
Authorization: Token votre_token
```

## 🚛 Gestion des Véhicules

### Lister les véhicules
```http
GET /api/vehicles/
Authorization: Token votre_token
```

### Créer un véhicule
```http
POST /api/vehicles/
Authorization: Token votre_token
Content-Type: application/json

{
    "identifier": "VH001",
    "vehicle_type": "TRUCK",
    "capacity_kg": 5000.0,
    "company": "Transport Kinshasa",
    "driver": 1
}
```

### Mettre à jour la position d'un véhicule
```http
POST /api/vehicles/{id}/update_position/
Authorization: Token votre_token
Content-Type: application/json

{
    "latitude": -4.4419,
    "longitude": 15.2663,
    "speed": 45.5,
    "heading": 180.0
}
```

### Récupérer l'historique des positions
```http
GET /api/vehicles/{id}/positions/?hours=24
Authorization: Token votre_token
```

### Assigner un véhicule à un utilisateur
```http
POST /api/vehicle/assign/
Authorization: Token votre_token
Content-Type: application/json

{
    "vehicle_id": 1,
    "user_id": 2
}
```

### Désassigner un véhicule
```http
POST /api/vehicle/unassign/
Authorization: Token votre_token
Content-Type: application/json

{
    "user_id": 2
}
```

## 📋 Missions

### Lister les missions
```http
GET /api/missions/
Authorization: Token votre_token
```

### Créer une mission
```http
POST /api/missions/
Authorization: Token votre_token
Content-Type: application/json

{
    "title": "Collecte Zone Centre",
    "description": "Mission de collecte dans le centre-ville",
    "assigned_to": 1,
    "vehicle": 1,
    "zone": 1,
    "scheduled_at": "2024-01-15T08:00:00Z"
}
```

### Démarrer une mission
```http
POST /api/missions/{id}/start/
Authorization: Token votre_token
```

### Terminer une mission
```http
POST /api/missions/{id}/complete/
Authorization: Token votre_token
```

## 🗑️ Collectes

### Lister les collectes
```http
GET /api/collectes/
Authorization: Token votre_token
```

### Enregistrer une collecte
```http
POST /api/collectes/
Authorization: Token votre_token
Content-Type: application/json

{
    "mission": "uuid-de-la-mission",
    "point": 1,
    "vehicle": 1,
    "waste_type": "PLASTIQUE",
    "weight_kg": 150.5,
    "latitude": -4.4419,
    "longitude": 15.2663,
    "anomaly": "Aucune anomalie détectée"
}
```

### Statistiques des collectes
```http
GET /api/collectes/stats/?start_date=2024-01-01&end_date=2024-01-31
Authorization: Token votre_token
```

**Réponse :**
```json
{
    "total_collectes": 45,
    "total_weight": 2500.5,
    "by_type": [
        {
            "waste_type": "PLASTIQUE",
            "count": 20,
            "weight": 1000.0
        },
        {
            "waste_type": "ORGANIQUE",
            "count": 25,
            "weight": 1500.5
        }
    ]
}
```

## ⚠️ Anomalies

### Lister les anomalies
```http
GET /api/anomalies/
Authorization: Token votre_token
```

### Signaler une anomalie
```http
POST /api/anomalies/
Authorization: Token votre_token
Content-Type: application/json

{
    "type": "DECHARGE_ILLICITE",
    "description": "Décharge illégale découverte près du marché",
    "latitude": -4.4419,
    "longitude": 15.2663
}
```

### Signaler une anomalie via API mobile
```http
POST /api/anomaly/report/
Content-Type: application/json

{
    "type": "BLOCAGE_ROUTE",
    "description": "Route bloquée par des déchets",
    "latitude": -4.4419,
    "longitude": 15.2663,
    "user_id": 1
}
```

## 📊 Statistiques

### Statistiques générales
```http
GET /api/stats/
```

**Réponse :**
```json
{
    "total_collectes": 150,
    "total_weight": 5000.5,
    "active_vehicles": 8,
    "pending_missions": 3,
    "open_anomalies": 5,
    "communes_count": 12
}
```

## 🔄 Mise à jour de position (Mobile)

### Mettre à jour la position d'un véhicule
```http
POST /api/vehicle/position/
Content-Type: application/json

{
    "vehicle_id": 1,
    "latitude": -4.4419,
    "longitude": 15.2663,
    "speed": 45.5,
    "heading": 180.0
}
```

## 📱 Exemples d'Utilisation

### Exemple complet : Créer une mission et enregistrer une collecte

1. **Créer une mission :**
```http
POST /api/missions/
Authorization: Token votre_token
Content-Type: application/json

{
    "title": "Collecte Matin",
    "description": "Collecte des déchets du matin",
    "assigned_to": 1,
    "vehicle": 1,
    "zone": 1
}
```

2. **Démarrer la mission :**
```http
POST /api/missions/{mission_id}/start/
Authorization: Token votre_token
```

3. **Enregistrer une collecte :**
```http
POST /api/collectes/
Authorization: Token votre_token
Content-Type: application/json

{
    "mission": "uuid-de-la-mission",
    "point": 1,
    "vehicle": 1,
    "waste_type": "MIXTE",
    "weight_kg": 200.0,
    "latitude": -4.4419,
    "longitude": 15.2663
}
```

4. **Terminer la mission :**
```http
POST /api/missions/{mission_id}/complete/
Authorization: Token votre_token
```

## 🚨 Codes d'Erreur

| Code | Description |
|------|-------------|
| 200 | Succès |
| 201 | Créé avec succès |
| 400 | Requête invalide |
| 401 | Non authentifié |
| 403 | Accès refusé |
| 404 | Ressource non trouvée |
| 500 | Erreur serveur |

## 📝 Formats de Données

### Rôles utilisateurs
- `ADMIN` - Administrateur
- `SUPERVISOR` - Superviseur
- `AGENT` - Agent de terrain
- `PARTNER` - Entreprise partenaire
- `VIEWER` - Visiteur

### Types de véhicules
- `TRUCK` - Camion
- `TRICYCLE` - Tricycle
- `PICKUP` - Pick-up

### Types d'anomalies
- `DECHARGE_ILLICITE` - Décharge illégale
- `BLOCAGE_ROUTE` - Blocage de route
- `ZONE_RISQUE` - Zone à risque
- `AUTRE` - Autre

### Statuts de mission
- `ASSIGNED` - Assignée
- `IN_PROGRESS` - En cours
- `DONE` - Terminée
- `CANCELLED` - Annulée

## 🔧 Configuration CORS

Pour les applications frontend, configurez CORS dans `settings.py` :

```python
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",
    "http://127.0.0.1:3000",
    "http://localhost:8080",
]
```

## 📚 Outils de Test

### cURL
```bash
# Test d'authentification
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "password"}'

# Lister les véhicules
curl -X GET http://localhost:8000/api/vehicles/ \
  -H "Authorization: Token votre_token"
```

### Postman
Importez la collection d'API ou créez vos propres requêtes en utilisant les exemples ci-dessus.

---

**GeoPortail API** - Documentation complète pour l'intégration et l'utilisation de l'API REST 🇨🇩

