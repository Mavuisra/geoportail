# -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from mygeo.models import Mission, Vehicle, ZoneIntervention, User
from django.utils import timezone
from datetime import datetime, timedelta
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Crée des missions supplémentaires pour les tests'

    def handle(self, *args, **options):
        self.stdout.write('Création de missions supplémentaires...')
        
        # Récupérer les utilisateurs agents et superviseurs
        agents = User.objects.filter(role__in=['AGENT', 'SUPERVISOR'])
        vehicles = Vehicle.objects.filter(active=True)
        zones = ZoneIntervention.objects.all()
        
        if not agents.exists():
            self.stdout.write(self.style.ERROR('Aucun agent trouvé. Exécutez d\'abord load_sample_data.'))
            return
            
        if not vehicles.exists():
            self.stdout.write(self.style.ERROR('Aucun véhicule trouvé. Exécutez d\'abord load_sample_data.'))
            return
            
        if not zones.exists():
            self.stdout.write(self.style.ERROR('Aucune zone trouvée. Exécutez d\'abord load_sample_data.'))
            return
        
        # Types de missions
        mission_types = [
            {
                'title': 'Collecte des déchets - Marché Central',
                'description': 'Collecte quotidienne des déchets du marché central de Kinshasa. Priorité haute.',
                'status': 'ASSIGNED'
            },
            {
                'title': 'Nettoyage Avenue Kasa-Vubu',
                'description': 'Nettoyage complet de l\'avenue Kasa-Vubu et des rues adjacentes.',
                'status': 'IN_PROGRESS'
            },
            {
                'title': 'Évacuation décharge illégale',
                'description': 'Évacuation d\'une décharge illégale signalée par les habitants.',
                'status': 'ASSIGNED'
            },
            {
                'title': 'Collecte zone résidentielle',
                'description': 'Collecte des déchets dans la zone résidentielle de Lemba.',
                'status': 'DONE'
            },
            {
                'title': 'Inspection points de collecte',
                'description': 'Inspection et maintenance des points de collecte de la zone est.',
                'status': 'ASSIGNED'
            },
            {
                'title': 'Nettoyage après inondation',
                'description': 'Nettoyage urgent après les inondations dans la zone ouest.',
                'status': 'IN_PROGRESS'
            },
            {
                'title': 'Collecte déchets plastiques',
                'description': 'Collecte spécialisée des déchets plastiques dans le centre-ville.',
                'status': 'ASSIGNED'
            },
            {
                'title': 'Formation équipe de terrain',
                'description': 'Formation des nouveaux agents sur les procédures de collecte.',
                'status': 'DONE'
            },
            {
                'title': 'Maintenance véhicules',
                'description': 'Maintenance préventive des véhicules de collecte.',
                'status': 'CANCELLED'
            },
            {
                'title': 'Collecte urgente hôpital',
                'description': 'Collecte urgente des déchets médicaux de l\'hôpital général.',
                'status': 'ASSIGNED'
            },
            {
                'title': 'Nettoyage plage du fleuve',
                'description': 'Nettoyage de la plage du fleuve Congo et des berges.',
                'status': 'IN_PROGRESS'
            },
            {
                'title': 'Collecte déchets électroniques',
                'description': 'Collecte spécialisée des déchets électroniques et électriques.',
                'status': 'ASSIGNED'
            },
            {
                'title': 'Sensibilisation citoyens',
                'description': 'Campagne de sensibilisation sur le tri des déchets.',
                'status': 'DONE'
            },
            {
                'title': 'Évacuation déchets dangereux',
                'description': 'Évacuation sécurisée de déchets dangereux découverts.',
                'status': 'ASSIGNED'
            },
            {
                'title': 'Nettoyage marché de nuit',
                'description': 'Nettoyage nocturne du marché de Gambela.',
                'status': 'IN_PROGRESS'
            }
        ]
        
        missions_created = 0
        
        for i, mission_data in enumerate(mission_types):
            # Assigner aléatoirement un agent
            assigned_agent = random.choice(agents)
            
            # Assigner aléatoirement un véhicule
            assigned_vehicle = random.choice(vehicles) if vehicles.exists() else None
            
            # Assigner aléatoirement une zone
            assigned_zone = random.choice(zones) if zones.exists() else None
            
            # Créer la mission
            mission = Mission.objects.create(
                title=mission_data['title'],
                description=mission_data['description'],
                assigned_to=assigned_agent,
                vehicle=assigned_vehicle,
                zone=assigned_zone,
                status=mission_data['status'],
                scheduled_at=timezone.now() + timedelta(
                    hours=random.randint(-24, 72),  # Entre hier et dans 3 jours
                    minutes=random.randint(0, 59)
                )
            )
            
            # Ajouter des timestamps selon le statut
            if mission_data['status'] == 'IN_PROGRESS':
                mission.started_at = timezone.now() - timedelta(hours=random.randint(1, 8))
            elif mission_data['status'] == 'DONE':
                mission.started_at = timezone.now() - timedelta(hours=random.randint(8, 24))
                mission.ended_at = timezone.now() - timedelta(hours=random.randint(1, 8))
            elif mission_data['status'] == 'CANCELLED':
                mission.started_at = timezone.now() - timedelta(hours=random.randint(1, 4))
                mission.ended_at = timezone.now() - timedelta(hours=random.randint(1, 2))
            
            mission.save()
            missions_created += 1
            
            self.stdout.write(f'Mission créée: {mission.title} - {mission.get_status_display()}')
        
        self.stdout.write(
            self.style.SUCCESS(f'{missions_created} missions supplémentaires créées avec succès!')
        )
        
        # Afficher les statistiques
        total_missions = Mission.objects.count()
        assigned_missions = Mission.objects.filter(status='ASSIGNED').count()
        in_progress_missions = Mission.objects.filter(status='IN_PROGRESS').count()
        done_missions = Mission.objects.filter(status='DONE').count()
        cancelled_missions = Mission.objects.filter(status='CANCELLED').count()
        
        self.stdout.write('\n=== STATISTIQUES DES MISSIONS ===')
        self.stdout.write(f'Total des missions: {total_missions}')
        self.stdout.write(f'Assignées: {assigned_missions}')
        self.stdout.write(f'En cours: {in_progress_missions}')
        self.stdout.write(f'Terminées: {done_missions}')
        self.stdout.write(f'Annulées: {cancelled_missions}')






