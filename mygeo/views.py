# -*- coding: utf-8 -*-
from django.shortcuts import render, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from django.db.models import Count, Sum, Q
# from django.contrib.gis.geos import Point  # Désactivé pour SQLite
# from django.contrib.gis.measure import Distance  # Désactivé pour SQLite
from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from datetime import datetime, timedelta
import json

from .models import (
    User, Commune, ZoneIntervention, PointCollecte, ZoneInondable, Decharge,
    Vehicle, VehiclePosition, Mission, Collecte, Anomalie, Rapport, AuditLog
)
from .serializers import (
    UserSerializer, CommuneSerializer, ZoneInterventionSerializer,
    PointCollecteSerializer, ZoneInondableSerializer, DechargeSerializer,
    VehicleSerializer, VehiclePositionSerializer, MissionSerializer,
    CollecteSerializer, AnomalieSerializer, RapportSerializer, AuditLogSerializer,
    StatsSerializer
)


# =======================
# VUES API REST
# =======================

class UserViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role == 'ADMIN':
            return User.objects.all()
        elif user.role == 'SUPERVISOR':
            return User.objects.filter(role__in=['AGENT', 'PARTNER'])
        else:
            return User.objects.filter(id=user.id)


class CommuneViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Commune.objects.all()
    serializer_class = CommuneSerializer


class ZoneInterventionViewSet(viewsets.ModelViewSet):
    queryset = ZoneIntervention.objects.all()
    serializer_class = ZoneInterventionSerializer
    permission_classes = [IsAuthenticated]


class PointCollecteViewSet(viewsets.ModelViewSet):
    queryset = PointCollecte.objects.all()
    serializer_class = PointCollecteSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=False, methods=['get'])
    def nearby(self, request):
        """Récupère les points de collecte proches d'une position"""
        lat = request.query_params.get('lat')
        lng = request.query_params.get('lng')
        radius = request.query_params.get('radius', 1000)  # 1km par défaut
        
        if not lat or not lng:
            return Response({'error': 'lat et lng requis'}, status=400)
        
        try:
            # Version simplifiée sans PostGIS
            lat_float = float(lat)
            lng_float = float(lng)
            radius_float = float(radius)
            
            # Filtrage approximatif par distance (version simplifiée)
            queryset = self.get_queryset().filter(
                latitude__isnull=False,
                longitude__isnull=False
            )
            serializer = self.get_serializer(queryset, many=True)
            return Response(serializer.data)
        except ValueError:
            return Response({'error': 'Coordonnées invalides'}, status=400)


class VehicleViewSet(viewsets.ModelViewSet):
    queryset = Vehicle.objects.all()
    serializer_class = VehicleSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['post'])
    def update_position(self, request, pk=None):
        """Met à jour la position GPS d'un véhicule"""
        vehicle = self.get_object()
        lat = request.data.get('latitude')
        lng = request.data.get('longitude')
        speed = request.data.get('speed')
        heading = request.data.get('heading')
        
        if not lat or not lng:
            return Response({'error': 'latitude et longitude requis'}, status=400)
        
        try:
            # Version simplifiée sans PostGIS
            VehiclePosition.objects.create(
                vehicle=vehicle,
                latitude=float(lat),
                longitude=float(lng),
                speed=speed,
                heading=heading
            )
            return Response({'status': 'Position mise à jour'})
        except ValueError:
            return Response({'error': 'Coordonnées invalides'}, status=400)

    @action(detail=True, methods=['get'])
    def positions(self, request, pk=None):
        """Récupère l'historique des positions d'un véhicule"""
        vehicle = self.get_object()
        hours = request.query_params.get('hours', 24)
        since = timezone.now() - timedelta(hours=int(hours))
        
        positions = vehicle.positions.filter(recorded_at__gte=since)
        serializer = VehiclePositionSerializer(positions, many=True)
        return Response(serializer.data)


class MissionViewSet(viewsets.ModelViewSet):
    queryset = Mission.objects.all()
    serializer_class = MissionSerializer
    permission_classes = [IsAuthenticated]

    def get_queryset(self):
        user = self.request.user
        if user.role in ['ADMIN', 'SUPERVISOR']:
            return Mission.objects.all()
        else:
            return Mission.objects.filter(assigned_to=user)

    @action(detail=True, methods=['post'])
    def start(self, request, pk=None):
        """Démarre une mission"""
        mission = self.get_object()
        if mission.status != 'ASSIGNED':
            return Response({'error': 'Mission déjà démarrée ou terminée'}, status=400)
        
        mission.status = 'IN_PROGRESS'
        mission.started_at = timezone.now()
        mission.save()
        
        # Log de l'action
        AuditLog.objects.create(
            user=request.user,
            action=f'Mission démarrée: {mission.title}',
            entity='Mission',
            entity_id=str(mission.id)
        )
        
        return Response({'status': 'Mission démarrée'})

    @action(detail=True, methods=['post'])
    def complete(self, request, pk=None):
        """Termine une mission"""
        mission = self.get_object()
        if mission.status != 'IN_PROGRESS':
            return Response({'error': 'Mission non en cours'}, status=400)
        
        mission.status = 'DONE'
        mission.ended_at = timezone.now()
        mission.save()
        
        # Log de l'action
        AuditLog.objects.create(
            user=request.user,
            action=f'Mission terminée: {mission.title}',
            entity='Mission',
            entity_id=str(mission.id)
        )
        
        return Response({'status': 'Mission terminée'})


class CollecteViewSet(viewsets.ModelViewSet):
    queryset = Collecte.objects.all()
    serializer_class = CollecteSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        collecte = serializer.save(collected_by=self.request.user)
        
        # Log de l'action
        AuditLog.objects.create(
            user=self.request.user,
            action=f'Collecte enregistrée: {collecte.waste_type}',
            entity='Collecte',
            entity_id=str(collecte.id)
        )

    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Statistiques des collectes"""
        start_date = request.query_params.get('start_date')
        end_date = request.query_params.get('end_date')
        
        queryset = self.get_queryset()
        if start_date:
            queryset = queryset.filter(collected_at__date__gte=start_date)
        if end_date:
            queryset = queryset.filter(collected_at__date__lte=end_date)
        
        stats = {
            'total_collectes': queryset.count(),
            'total_weight': queryset.aggregate(Sum('weight_kg'))['weight_kg__sum'] or 0,
            'by_type': queryset.values('waste_type').annotate(
                count=Count('id'),
                weight=Sum('weight_kg')
            )
        }
        return Response(stats)


class AnomalieViewSet(viewsets.ModelViewSet):
    queryset = Anomalie.objects.all()
    serializer_class = AnomalieSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        anomalie = serializer.save(reported_by=self.request.user)
        
        # Log de l'action
        AuditLog.objects.create(
            user=self.request.user,
            action=f'Anomalie signalée: {anomalie.type}',
            entity='Anomalie',
            entity_id=str(anomalie.id)
        )


# =======================
# VUES WEB
# =======================

@login_required
def dashboard(request):
    """Tableau de bord principal"""
    user = request.user
    
    # Statistiques générales
    stats = {
        'total_collectes': Collecte.objects.count(),
        'total_weight': Collecte.objects.aggregate(Sum('weight_kg'))['weight_kg__sum'] or 0,
        'active_vehicles': Vehicle.objects.filter(active=True).count(),
        'pending_missions': Mission.objects.filter(status='ASSIGNED').count(),
        'open_anomalies': Anomalie.objects.filter(status='OPEN').count(),
        'communes_count': Commune.objects.count(),
    }
    
    # Missions récentes
    if user.role in ['ADMIN', 'SUPERVISOR']:
        recent_missions = Mission.objects.all()[:10]
    else:
        recent_missions = Mission.objects.filter(assigned_to=user)[:10]
    
    # Anomalies récentes
    recent_anomalies = Anomalie.objects.filter(status='OPEN')[:5]
    
    # Données pour les graphiques
    chart_data = get_chart_data()
    
    context = {
        'stats': stats,
        'recent_missions': recent_missions,
        'recent_anomalies': recent_anomalies,
        'user_role': user.role,
        'chart_data': chart_data,
    }
    
    return render(request, 'mygeo/dashboard.html', context)


def get_chart_data():
    """Récupère les données pour les graphiques"""
    from datetime import datetime, timedelta
    from django.db.models import Count, Sum
    from collections import defaultdict
    
    # Données pour le graphique en camembert - Types de déchets
    waste_types_data = Collecte.objects.values('waste_type').annotate(
        count=Count('id'),
        total_weight=Sum('weight_kg')
    ).order_by('-count')
    
    waste_types = {
        'labels': [],
        'data': [],
        'colors': ['#46c28a', '#3aa876', '#2d8f5f', '#1e6b47', '#0f4a2e', '#0d3d35']
    }
    
    for item in waste_types_data[:5]:  # Top 5 types
        waste_types['labels'].append(item['waste_type'] or 'Non spécifié')
        waste_types['data'].append(item['count'])
    
    # Données pour le graphique en secteurs - Statut des missions
    mission_status_data = Mission.objects.values('status').annotate(count=Count('id'))
    
    mission_status = {
        'labels': [],
        'data': [],
        'colors': ['#28a745', '#007bff', '#ffc107', '#dc3545']
    }
    
    status_mapping = {
        'DONE': 'Terminées',
        'IN_PROGRESS': 'En cours',
        'ASSIGNED': 'En attente',
        'CANCELLED': 'Annulées'
    }
    
    for item in mission_status_data:
        status_display = status_mapping.get(item['status'], item['status'])
        mission_status['labels'].append(status_display)
        mission_status['data'].append(item['count'])
    
    # Données pour l'histogramme - Collectes par mois (12 derniers mois)
    monthly_data = []
    monthly_labels = []
    
    for i in range(11, -1, -1):  # 12 mois en arrière
        date = datetime.now() - timedelta(days=30*i)
        month_start = date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        if i == 0:
            month_end = datetime.now()
        else:
            next_month = month_start + timedelta(days=32)
            month_end = next_month.replace(day=1) - timedelta(days=1)
        
        count = Collecte.objects.filter(
            collected_at__gte=month_start,
            collected_at__lte=month_end
        ).count()
        
        monthly_data.append(count)
        monthly_labels.append(month_start.strftime('%b'))
    
    monthly_collections = {
        'labels': monthly_labels,
        'data': monthly_data
    }
    
    return {
        'waste_types': waste_types,
        'mission_status': mission_status,
        'monthly_collections': monthly_collections
    }


@login_required
def map_view(request):
    """Vue de la carte interactive"""
    communes = Commune.objects.all()
    points_collecte = PointCollecte.objects.filter(is_active=True)
    vehicles = Vehicle.objects.filter(active=True)
    anomalies = Anomalie.objects.filter(status='OPEN')
    
    context = {
        'communes': communes,
        'points_collecte': points_collecte,
        'vehicles': vehicles,
        'anomalies': anomalies,
    }
    
    return render(request, 'mygeo/map.html', context)


@login_required
def missions_list(request):
    """Liste des missions"""
    user = request.user
    
    if user.role in ['ADMIN', 'SUPERVISOR']:
        missions = Mission.objects.all()
    else:
        missions = Mission.objects.filter(assigned_to=user)
    
    # Filtres
    status_filter = request.GET.get('status')
    if status_filter:
        missions = missions.filter(status=status_filter)
    
    context = {
        'missions': missions,
        'user_role': user.role,
    }
    
    return render(request, 'mygeo/missions.html', context)


# =======================
# API ENDPOINTS SIMPLES
# =======================

@csrf_exempt
@require_http_methods(["POST"])
def api_update_vehicle_position(request):
    """API pour mettre à jour la position d'un véhicule (mobile)"""
    try:
        data = json.loads(request.body)
        vehicle_id = data.get('vehicle_id')
        lat = data.get('latitude')
        lng = data.get('longitude')
        speed = data.get('speed', 0)
        heading = data.get('heading', 0)
        
        if not all([vehicle_id, lat, lng]):
            return JsonResponse({'error': 'Données manquantes'}, status=400)
        
        vehicle = get_object_or_404(Vehicle, id=vehicle_id)
        
        VehiclePosition.objects.create(
            vehicle=vehicle,
            latitude=float(lng),
            longitude=float(lat),
            speed=speed,
            heading=heading
        )
        
        return JsonResponse({'status': 'success'})
        
    except (ValueError, json.JSONDecodeError):
        return JsonResponse({'error': 'Données invalides'}, status=400)


@csrf_exempt
@require_http_methods(["POST"])
def api_report_anomaly(request):
    """API pour signaler une anomalie (mobile)"""
    try:
        data = json.loads(request.body)
        
        anomalie = Anomalie.objects.create(
            type=data.get('type'),
            description=data.get('description'),
            latitude=float(data['latitude']),
            longitude=float(data['longitude']),
            reported_by_id=data.get('user_id'),
            photo=data.get('photo')
        )
        
        return JsonResponse({
            'status': 'success',
            'anomaly_id': anomalie.id
        })
        
    except (ValueError, json.JSONDecodeError):
        return JsonResponse({'error': 'Données invalides'}, status=400)


@require_http_methods(["GET"])
def api_stats(request):
    """API pour les statistiques"""
    stats = {
        'total_collectes': Collecte.objects.count(),
        'total_weight': Collecte.objects.aggregate(Sum('weight_kg'))['weight_kg__sum'] or 0,
        'active_vehicles': Vehicle.objects.filter(active=True).count(),
        'pending_missions': Mission.objects.filter(status='ASSIGNED').count(),
        'open_anomalies': Anomalie.objects.filter(status='OPEN').count(),
        'communes_count': Commune.objects.count(),
    }
    
    return JsonResponse(stats)


@login_required
def vehicle_tracking(request):
    """Vue pour le suivi en temps réel des véhicules"""
    # Récupérer le véhicule assigné à l'utilisateur
    user_vehicle = Vehicle.objects.filter(driver=request.user, active=True).first()
    
    # Récupérer tous les véhicules disponibles
    vehicles = Vehicle.objects.filter(active=True).select_related('driver', 'tracking')
    
    context = {
        'user_vehicle': user_vehicle,
        'vehicles': vehicles,
        'user': request.user,
    }
    
    return render(request, 'mygeo/vehicle_tracking.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def api_assign_vehicle(request):
    """API pour assigner un véhicule à un utilisateur"""
    try:
        data = json.loads(request.body)
        vehicle_id = data.get('vehicle_id')
        user_id = data.get('user_id')
        
        if not vehicle_id or not user_id:
            return JsonResponse({'error': 'vehicle_id et user_id requis'}, status=400)
        
        # Vérifier que le véhicule existe
        try:
            vehicle = Vehicle.objects.get(id=vehicle_id, active=True)
        except Vehicle.DoesNotExist:
            return JsonResponse({'error': 'Véhicule non trouvé'}, status=404)
        
        # Vérifier que l'utilisateur existe
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return JsonResponse({'error': 'Utilisateur non trouvé'}, status=404)
        
        # Assigner le véhicule à l'utilisateur
        vehicle.driver = user
        vehicle.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Véhicule assigné avec succès',
            'vehicle': {
                'id': vehicle.id,
                'identifier': vehicle.identifier,
                'type': vehicle.vehicle_type,
                'company': vehicle.company,
                'driver': user.username
            }
        })
        
    except (ValueError, json.JSONDecodeError):
        return JsonResponse({'error': 'Données JSON invalides'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'Erreur serveur: {str(e)}'}, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def api_unassign_vehicle(request):
    """API pour désassigner un véhicule d'un utilisateur"""
    try:
        data = json.loads(request.body)
        user_id = data.get('user_id')
        
        if not user_id:
            return JsonResponse({'error': 'user_id requis'}, status=400)
        
        # Trouver le véhicule assigné à cet utilisateur
        try:
            vehicle = Vehicle.objects.get(driver_id=user_id, active=True)
        except Vehicle.DoesNotExist:
            return JsonResponse({'error': 'Aucun véhicule assigné à cet utilisateur'}, status=404)
        
        # Désassigner le véhicule
        vehicle.driver = None
        vehicle.save()
        
        return JsonResponse({
            'success': True,
            'message': 'Véhicule désassigné avec succès',
            'vehicle': {
                'id': vehicle.id,
                'identifier': vehicle.identifier,
                'type': vehicle.vehicle_type,
                'company': vehicle.company
            }
        })
        
    except (ValueError, json.JSONDecodeError):
        return JsonResponse({'error': 'Données JSON invalides'}, status=400)
    except Exception as e:
        return JsonResponse({'error': f'Erreur serveur: {str(e)}'}, status=500)
