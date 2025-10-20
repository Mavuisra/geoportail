# -*- coding: utf-8 -*-
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from mygeo.models import Vehicle, VehicleTracking, VehiclePosition
from django.utils import timezone
import random

User = get_user_model()

class Command(BaseCommand):
    help = 'Créer des données de suivi de véhicules pour les tests'

    def handle(self, *args, **options):
        self.stdout.write('Création des données de suivi de véhicules...')
        
        # Récupérer les véhicules existants
        vehicles = Vehicle.objects.filter(active=True)
        
        if not vehicles.exists():
            self.stdout.write(
                self.style.WARNING('Aucun véhicule trouvé. Exécutez d\'abord load_sample_data.')
            )
            return
        
        # Créer des données de tracking pour chaque véhicule
        for vehicle in vehicles:
            # Créer ou récupérer le tracking
            tracking, created = VehicleTracking.objects.get_or_create(
                vehicle=vehicle,
                defaults={
                    'status': 'OFFLINE',
                    'is_tracking': False,
                    'battery_level': random.randint(20, 100),
                    'signal_strength': random.randint(50, 100)
                }
            )
            
            if created:
                self.stdout.write(f'Tracking créé pour {vehicle.identifier}')
            else:
                self.stdout.write(f'Tracking existant pour {vehicle.identifier}')
            
            # Créer quelques positions de test
            for i in range(3):
                VehiclePosition.objects.create(
                    vehicle=vehicle,
                    latitude=-4.4419 + random.uniform(-0.1, 0.1),
                    longitude=15.2663 + random.uniform(-0.1, 0.1),
                    speed=random.uniform(0, 50),
                    heading=random.uniform(0, 360),
                    recorded_at=timezone.now()
                )
        
        self.stdout.write(
            self.style.SUCCESS('Données de suivi de véhicules créées avec succès!')
        )






