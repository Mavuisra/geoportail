# -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from mygeo.models import (
    Commune, ZoneIntervention, PointCollecte, Vehicle, Mission, 
    Collecte, Anomalie, ZoneInondable, Decharge
)
from django.utils import timezone
from datetime import datetime, timedelta
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Charge des données d\'exemple pour GeoPortail'

    def handle(self, *args, **options):
        self.stdout.write('Chargement des données d\'exemple...')
        
        # Créer des communes
        communes_data = [
            {'name': 'Gombe', 'code': 'GOM'},
            {'name': 'Kinshasa Centre', 'code': 'KIN'},
            {'name': 'Lemba', 'code': 'LEM'},
            {'name': 'Matete', 'code': 'MAT'},
            {'name': 'Ngaliema', 'code': 'NGA'},
            {'name': 'Kalamu', 'code': 'KAL'},
            {'name': 'Kasa-Vubu', 'code': 'KAS'},
            {'name': 'Lingwala', 'code': 'LIN'},
            {'name': 'Barumbu', 'code': 'BAR'},
            {'name': 'Kinshasa Est', 'code': 'KIN2'},
        ]
        
        communes = []
        for commune_data in communes_data:
            commune, created = Commune.objects.get_or_create(
                code=commune_data['code'],
                defaults={'name': commune_data['name']}
            )
            communes.append(commune)
            if created:
                self.stdout.write(f'Commune créée: {commune.name}')
        
        # Créer des utilisateurs
        users_data = [
            {'username': 'superviseur1', 'email': 'superviseur1@geoportail.cd', 'role': 'SUPERVISOR', 'first_name': 'Jean', 'last_name': 'Mukendi'},
            {'username': 'agent1', 'email': 'agent1@geoportail.cd', 'role': 'AGENT', 'first_name': 'Marie', 'last_name': 'Kabila'},
            {'username': 'agent2', 'email': 'agent2@geoportail.cd', 'role': 'AGENT', 'first_name': 'Pierre', 'last_name': 'Tshisekedi'},
            {'username': 'partenaire1', 'email': 'partenaire1@geoportail.cd', 'role': 'PARTNER', 'first_name': 'Clean', 'last_name': 'Corp'},
        ]
        
        users = []
        for user_data in users_data:
            user, created = User.objects.get_or_create(
                username=user_data['username'],
                defaults={
                    'email': user_data['email'],
                    'role': user_data['role'],
                    'first_name': user_data['first_name'],
                    'last_name': user_data['last_name'],
                    'is_active': True
                }
            )
            if created:
                user.set_password('password123')
                user.save()
                self.stdout.write(f'Utilisateur créé: {user.username}')
            users.append(user)
        
        # Créer des zones d'intervention
        zones_data = [
            {'name': 'Zone Centre', 'commune': communes[0], 'description': 'Zone centrale de Kinshasa'},
            {'name': 'Zone Est', 'commune': communes[1], 'description': 'Zone est de la ville'},
            {'name': 'Zone Ouest', 'commune': communes[2], 'description': 'Zone ouest de la ville'},
            {'name': 'Zone Sud', 'commune': communes[3], 'description': 'Zone sud de la ville'},
        ]
        
        zones = []
        for zone_data in zones_data:
            zone, created = ZoneIntervention.objects.get_or_create(
                name=zone_data['name'],
                defaults={
                    'commune': zone_data['commune'],
                    'description': zone_data['description']
                }
            )
            zones.append(zone)
            if created:
                self.stdout.write(f'Zone créée: {zone.name}')
        
        # Créer des points de collecte
        points_data = [
            {'name': 'Point Marché Central', 'code': 'PC001', 'commune': communes[0], 'type_dechet': 'Mixte', 'capacity_kg': 1000},
            {'name': 'Point Avenue Kasa-Vubu', 'code': 'PC002', 'commune': communes[1], 'type_dechet': 'Plastique', 'capacity_kg': 500},
            {'name': 'Point Marché Gambela', 'code': 'PC003', 'commune': communes[2], 'type_dechet': 'Organique', 'capacity_kg': 800},
            {'name': 'Point Avenue 24 Novembre', 'code': 'PC004', 'commune': communes[3], 'type_dechet': 'Mixte', 'capacity_kg': 1200},
            {'name': 'Point Marché Liberté', 'code': 'PC005', 'commune': communes[4], 'type_dechet': 'Plastique', 'capacity_kg': 600},
        ]
        
        points = []
        for point_data in points_data:
            point, created = PointCollecte.objects.get_or_create(
                code=point_data['code'],
                defaults={
                    'name': point_data['name'],
                    'commune': point_data['commune'],
                    'type_dechet': point_data['type_dechet'],
                    'capacity_kg': point_data['capacity_kg'],
                    'latitude': -4.4419 + random.uniform(-0.1, 0.1),
                    'longitude': 15.2663 + random.uniform(-0.1, 0.1),
                    'is_active': True
                }
            )
            points.append(point)
            if created:
                self.stdout.write(f'Point de collecte créé: {point.name}')
        
        # Créer des véhicules
        vehicles_data = [
            {'identifier': 'TRUCK-001', 'vehicle_type': 'TRUCK', 'capacity_kg': 5000, 'company': 'CleanCorp', 'driver': users[1]},
            {'identifier': 'TRICYCLE-001', 'vehicle_type': 'TRICYCLE', 'capacity_kg': 200, 'company': 'EcoCollect', 'driver': users[2]},
            {'identifier': 'PICKUP-001', 'vehicle_type': 'PICKUP', 'capacity_kg': 1000, 'company': 'GreenService', 'driver': users[1]},
        ]
        
        vehicles = []
        for vehicle_data in vehicles_data:
            vehicle, created = Vehicle.objects.get_or_create(
                identifier=vehicle_data['identifier'],
                defaults={
                    'vehicle_type': vehicle_data['vehicle_type'],
                    'capacity_kg': vehicle_data['capacity_kg'],
                    'company': vehicle_data['company'],
                    'driver': vehicle_data['driver'],
                    'active': True
                }
            )
            vehicles.append(vehicle)
            if created:
                self.stdout.write(f'Véhicule créé: {vehicle.identifier}')
        
        # Créer des missions
        missions_data = [
            {'title': 'Collecte Marché Central', 'description': 'Collecte des déchets du marché central', 'assigned_to': users[1], 'vehicle': vehicles[0], 'zone': zones[0], 'status': 'ASSIGNED'},
            {'title': 'Nettoyage Avenue Kasa-Vubu', 'description': 'Nettoyage de l\'avenue Kasa-Vubu', 'assigned_to': users[2], 'vehicle': vehicles[1], 'zone': zones[1], 'status': 'IN_PROGRESS'},
            {'title': 'Collecte Zone Est', 'description': 'Collecte générale zone est', 'assigned_to': users[1], 'vehicle': vehicles[2], 'zone': zones[2], 'status': 'DONE'},
        ]
        
        missions = []
        for mission_data in missions_data:
            mission, created = Mission.objects.get_or_create(
                title=mission_data['title'],
                defaults={
                    'description': mission_data['description'],
                    'assigned_to': mission_data['assigned_to'],
                    'vehicle': mission_data['vehicle'],
                    'zone': mission_data['zone'],
                    'status': mission_data['status'],
                    'scheduled_at': timezone.now() + timedelta(hours=random.randint(1, 24))
                }
            )
            missions.append(mission)
            if created:
                self.stdout.write(f'Mission créée: {mission.title}')
        
        # Créer des collectes
        collectes_data = [
            {'mission': missions[0], 'point': points[0], 'collected_by': users[1], 'vehicle': vehicles[0], 'waste_type': 'Mixte', 'weight_kg': 450},
            {'mission': missions[1], 'point': points[1], 'collected_by': users[2], 'vehicle': vehicles[1], 'waste_type': 'Plastique', 'weight_kg': 180},
            {'mission': missions[2], 'point': points[2], 'collected_by': users[1], 'vehicle': vehicles[2], 'waste_type': 'Organique', 'weight_kg': 320},
        ]
        
        for collecte_data in collectes_data:
            collecte, created = Collecte.objects.get_or_create(
                mission=collecte_data['mission'],
                point=collecte_data['point'],
                defaults={
                    'collected_by': collecte_data['collected_by'],
                    'vehicle': collecte_data['vehicle'],
                    'waste_type': collecte_data['waste_type'],
                    'weight_kg': collecte_data['weight_kg'],
                    'latitude': -4.4419 + random.uniform(-0.1, 0.1),
                    'longitude': 15.2663 + random.uniform(-0.1, 0.1),
                    'collected_at': timezone.now() - timedelta(hours=random.randint(1, 48))
                }
            )
            if created:
                self.stdout.write(f'Collecte créée: {collecte.waste_type} - {collecte.weight_kg}kg')
        
        # Créer des anomalies
        anomalies_data = [
            {'type': 'DECHARGE_ILLICITE', 'description': 'Décharge illégale découverte près du marché', 'reported_by': users[1], 'latitude': -4.4419 + random.uniform(-0.1, 0.1), 'longitude': 15.2663 + random.uniform(-0.1, 0.1)},
            {'type': 'BLOCAGE_ROUTE', 'description': 'Route bloquée par des déchets', 'reported_by': users[2], 'latitude': -4.4419 + random.uniform(-0.1, 0.1), 'longitude': 15.2663 + random.uniform(-0.1, 0.1)},
            {'type': 'ZONE_RISQUE', 'description': 'Zone à risque d\'inondation', 'reported_by': users[1], 'latitude': -4.4419 + random.uniform(-0.1, 0.1), 'longitude': 15.2663 + random.uniform(-0.1, 0.1)},
        ]
        
        for anomalie_data in anomalies_data:
            anomalie, created = Anomalie.objects.get_or_create(
                type=anomalie_data['type'],
                description=anomalie_data['description'],
                defaults={
                    'reported_by': anomalie_data['reported_by'],
                    'latitude': anomalie_data['latitude'],
                    'longitude': anomalie_data['longitude'],
                    'reported_at': timezone.now() - timedelta(hours=random.randint(1, 72))
                }
            )
            if created:
                self.stdout.write(f'Anomalie créée: {anomalie.get_type_display()}')
        
        # Créer des zones inondables
        zones_inondables_data = [
            {'name': 'Zone Inondable Centre', 'commune': communes[0], 'risk_level': 3},
            {'name': 'Zone Inondable Est', 'commune': communes[1], 'risk_level': 2},
            {'name': 'Zone Inondable Ouest', 'commune': communes[2], 'risk_level': 4},
        ]
        
        for zone_data in zones_inondables_data:
            zone, created = ZoneInondable.objects.get_or_create(
                name=zone_data['name'],
                defaults={
                    'commune': zone_data['commune'],
                    'risk_level': zone_data['risk_level']
                }
            )
            if created:
                self.stdout.write(f'Zone inondable créée: {zone.name}')
        
        # Créer des décharges
        decharges_data = [
            {'name': 'Décharge Légale Kinshasa', 'status': 'LEGAL', 'commune': communes[0], 'discovered_by': users[0], 'latitude': -4.4419 + random.uniform(-0.1, 0.1), 'longitude': 15.2663 + random.uniform(-0.1, 0.1)},
            {'name': 'Décharge Illégale Marché', 'status': 'ILLEGAL', 'commune': communes[1], 'discovered_by': users[1], 'latitude': -4.4419 + random.uniform(-0.1, 0.1), 'longitude': 15.2663 + random.uniform(-0.1, 0.1)},
        ]
        
        for decharge_data in decharges_data:
            decharge, created = Decharge.objects.get_or_create(
                name=decharge_data['name'],
                defaults={
                    'status': decharge_data['status'],
                    'commune': decharge_data['commune'],
                    'discovered_by': decharge_data['discovered_by'],
                    'latitude': decharge_data['latitude'],
                    'longitude': decharge_data['longitude'],
                    'reported_at': timezone.now() - timedelta(days=random.randint(1, 30))
                }
            )
            if created:
                self.stdout.write(f'Décharge créée: {decharge.name}')
        
        self.stdout.write(
            self.style.SUCCESS('Données d\'exemple chargées avec succès!')
        )
        self.stdout.write('Vous pouvez maintenant vous connecter avec:')
        self.stdout.write('- admin / admin123 (superutilisateur)')
        self.stdout.write('- superviseur1 / password123')
        self.stdout.write('- agent1 / password123')
        self.stdout.write('- agent2 / password123')
