# -*- coding: utf-8 -*-
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework.authtoken.views import obtain_auth_token
from . import views

# Configuration du router pour les API REST
router = DefaultRouter()
router.register(r'users', views.UserViewSet)
router.register(r'communes', views.CommuneViewSet)
router.register(r'zones', views.ZoneInterventionViewSet)
router.register(r'points-collecte', views.PointCollecteViewSet)
router.register(r'vehicles', views.VehicleViewSet)
router.register(r'missions', views.MissionViewSet)
router.register(r'collectes', views.CollecteViewSet)
router.register(r'anomalies', views.AnomalieViewSet)

app_name = 'mygeo'

urlpatterns = [
    # =======================
    # VUES WEB
    # =======================
    path('', views.dashboard, name='dashboard'),
    path('map/', views.map_view, name='map'),
    path('missions/', views.missions_list, name='missions'),
    path('vehicle-tracking/', views.vehicle_tracking, name='vehicle_tracking'),
    
    # =======================
    # API REST
    # =======================
    path('api/', include(router.urls)),
    path('api/auth/token/', obtain_auth_token, name='api_token_auth'),
    
    # =======================
    # API ENDPOINTS SIMPLES
    # =======================
    path('api/vehicle/position/', views.api_update_vehicle_position, name='api_vehicle_position'),
    path('api/anomaly/report/', views.api_report_anomaly, name='api_report_anomaly'),
    path('api/stats/', views.api_stats, name='api_stats'),
    path('api/vehicle/assign/', views.api_assign_vehicle, name='api_assign_vehicle'),
    path('api/vehicle/unassign/', views.api_unassign_vehicle, name='api_unassign_vehicle'),
]
