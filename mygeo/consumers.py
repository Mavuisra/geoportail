# -*- coding: utf-8 -*-
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from django.utils import timezone
from .models import Vehicle, VehiclePosition, VehicleTracking
import asyncio

User = get_user_model()

class VehicleTrackingConsumer(AsyncWebsocketConsumer):
    """
    Consumer WebSocket pour le suivi en temps réel des véhicules.
    """
    
    async def connect(self):
        """Connexion WebSocket"""
        self.room_group_name = 'vehicle_tracking'
        
        # Rejoindre le groupe de suivi des véhicules
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
        
        # Envoyer un message de bienvenue
        await self.send(text_data=json.dumps({
            'type': 'connection_established',
            'message': 'Connexion WebSocket établie avec succès',
            'timestamp': timezone.now().isoformat()
        }))
        
        # Envoyer la liste des véhicules actuellement en ligne
        try:
            vehicles_data = await self.get_online_vehicles()
            await self.send(text_data=json.dumps({
                'type': 'initial_data',
                'vehicles': vehicles_data
            }))
        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': f'Erreur lors de la récupération des véhicules: {str(e)}'
            }))
    
    async def disconnect(self, close_code):
        """Déconnexion WebSocket"""
        # Quitter le groupe
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Réception de messages du client"""
        try:
            data = json.loads(text_data)
            message_type = data.get('type')
            
            if message_type == 'update_position':
                await self.handle_position_update(data)
            elif message_type == 'start_tracking':
                await self.handle_start_tracking(data)
            elif message_type == 'stop_tracking':
                await self.handle_stop_tracking(data)
            elif message_type == 'get_vehicles':
                vehicles_data = await self.get_online_vehicles()
                await self.send(text_data=json.dumps({
                    'type': 'vehicles_update',
                    'vehicles': vehicles_data
                }))
            elif message_type == 'test_message':
                await self.send(text_data=json.dumps({
                    'type': 'test_response',
                    'message': 'Message reçu avec succès!',
                    'original_message': data.get('message', ''),
                    'timestamp': timezone.now().isoformat()
                }))
                
        except json.JSONDecodeError:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Format JSON invalide'
            }))
        except Exception as e:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': f'Erreur: {str(e)}'
            }))
    
    async def handle_position_update(self, data):
        """Gestion de la mise à jour de position"""
        vehicle_id = data.get('vehicle_id')
        latitude = data.get('latitude')
        longitude = data.get('longitude')
        speed = data.get('speed', 0)
        heading = data.get('heading', 0)
        
        if not all([vehicle_id, latitude, longitude]):
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Données de position manquantes'
            }))
            return
        
        # Mettre à jour la position en base de données
        position_data = await self.update_vehicle_position(
            vehicle_id, latitude, longitude, speed, heading
        )
        
        if position_data:
            # Diffuser la mise à jour à tous les clients connectés
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'vehicle_position_update',
                    'vehicle_id': vehicle_id,
                    'position': position_data
                }
            )
    
    async def handle_start_tracking(self, data):
        """Démarrage du suivi d'un véhicule"""
        vehicle_id = data.get('vehicle_id')
        user_id = data.get('user_id')
        
        if not vehicle_id or not user_id:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'ID véhicule ou utilisateur manquant'
            }))
            return
        
        # Activer le suivi
        success = await self.start_vehicle_tracking(vehicle_id, user_id)
        
        if success:
            await self.send(text_data=json.dumps({
                'type': 'tracking_started',
                'vehicle_id': vehicle_id,
                'message': 'Suivi démarré avec succès'
            }))
            
            # Notifier tous les clients
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'vehicle_status_update',
                    'vehicle_id': vehicle_id,
                    'status': 'ONLINE',
                    'is_tracking': True
                }
            )
        else:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'Impossible de démarrer le suivi'
            }))
    
    async def handle_stop_tracking(self, data):
        """Arrêt du suivi d'un véhicule"""
        vehicle_id = data.get('vehicle_id')
        
        if not vehicle_id:
            await self.send(text_data=json.dumps({
                'type': 'error',
                'message': 'ID véhicule manquant'
            }))
            return
        
        # Désactiver le suivi
        success = await self.stop_vehicle_tracking(vehicle_id)
        
        if success:
            await self.send(text_data=json.dumps({
                'type': 'tracking_stopped',
                'vehicle_id': vehicle_id,
                'message': 'Suivi arrêté'
            }))
            
            # Notifier tous les clients
            await self.channel_layer.group_send(
                self.room_group_name,
                {
                    'type': 'vehicle_status_update',
                    'vehicle_id': vehicle_id,
                    'status': 'OFFLINE',
                    'is_tracking': False
                }
            )
    
    async def vehicle_position_update(self, event):
        """Diffusion de la mise à jour de position"""
        await self.send(text_data=json.dumps({
            'type': 'position_update',
            'vehicle_id': event['vehicle_id'],
            'position': event['position']
        }))
    
    async def vehicle_status_update(self, event):
        """Diffusion de la mise à jour de statut"""
        await self.send(text_data=json.dumps({
            'type': 'status_update',
            'vehicle_id': event['vehicle_id'],
            'status': event['status'],
            'is_tracking': event['is_tracking']
        }))
    
    @database_sync_to_async
    def get_online_vehicles(self):
        """Récupérer la liste des véhicules en ligne"""
        vehicles = []
        for vehicle in Vehicle.objects.filter(active=True).select_related('driver'):
            try:
                tracking = vehicle.tracking
                if tracking and tracking.is_online:
                    last_position = tracking.last_position
                    vehicles.append({
                        'id': vehicle.id,
                        'identifier': vehicle.identifier,
                        'type': vehicle.vehicle_type,
                        'driver': vehicle.driver.username if vehicle.driver else None,
                        'status': tracking.status,
                        'is_tracking': tracking.is_tracking,
                        'last_seen': tracking.last_seen.isoformat(),
                        'position': {
                            'lat': last_position.latitude if last_position else None,
                            'lng': last_position.longitude if last_position else None,
                            'speed': last_position.speed if last_position else 0,
                            'heading': last_position.heading if last_position else 0,
                        } if last_position else None
                    })
            except VehicleTracking.DoesNotExist:
                # Le véhicule n'a pas encore de tracking
                continue
        return vehicles
    
    @database_sync_to_async
    def update_vehicle_position(self, vehicle_id, latitude, longitude, speed, heading):
        """Mettre à jour la position d'un véhicule"""
        try:
            vehicle = Vehicle.objects.get(id=vehicle_id)
            
            # Créer une nouvelle position
            position = VehiclePosition.objects.create(
                vehicle=vehicle,
                latitude=latitude,
                longitude=longitude,
                speed=speed,
                heading=heading,
                recorded_at=timezone.now()
            )
            
            # Mettre à jour le tracking
            tracking, created = VehicleTracking.objects.get_or_create(
                vehicle=vehicle,
                defaults={'status': 'MOVING' if speed > 5 else 'STOPPED'}
            )
            
            tracking.last_position = position
            tracking.status = 'MOVING' if speed > 5 else 'STOPPED'
            tracking.last_seen = timezone.now()
            tracking.save()
            
            return {
                'lat': latitude,
                'lng': longitude,
                'speed': speed,
                'heading': heading,
                'timestamp': position.recorded_at.isoformat(),
                'status': tracking.status
            }
            
        except Vehicle.DoesNotExist:
            return None
    
    @database_sync_to_async
    def start_vehicle_tracking(self, vehicle_id, user_id):
        """Démarrer le suivi d'un véhicule"""
        try:
            vehicle = Vehicle.objects.get(id=vehicle_id)
            user = User.objects.get(id=user_id)
            
            # Vérifier que l'utilisateur peut conduire ce véhicule
            if vehicle.driver != user and user.role not in ['ADMIN', 'SUPERVISOR']:
                return False
            
            tracking, created = VehicleTracking.objects.get_or_create(
                vehicle=vehicle,
                defaults={'status': 'ONLINE', 'is_tracking': True}
            )
            
            tracking.status = 'ONLINE'
            tracking.is_tracking = True
            tracking.last_seen = timezone.now()
            tracking.save()
            
            return True
            
        except (Vehicle.DoesNotExist, User.DoesNotExist):
            return False
    
    @database_sync_to_async
    def stop_vehicle_tracking(self, vehicle_id):
        """Arrêter le suivi d'un véhicule"""
        try:
            vehicle = Vehicle.objects.get(id=vehicle_id)
            tracking = getattr(vehicle, 'tracking', None)
            
            if tracking:
                tracking.status = 'OFFLINE'
                tracking.is_tracking = False
                tracking.save()
                return True
            
            return False
            
        except Vehicle.DoesNotExist:
            return False
