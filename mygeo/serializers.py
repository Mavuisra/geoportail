# -*- coding: utf-8 -*-
from rest_framework import serializers
# from django.contrib.gis.geos import Point  # Désactivé pour SQLite
from .models import (
    User, Commune, ZoneIntervention, PointCollecte, ZoneInondable, Decharge,
    Vehicle, VehiclePosition, Mission, Collecte, Anomalie, Rapport, AuditLog
)


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'role', 'phone', 'organization', 'is_active', 'created_at']
        read_only_fields = ['id', 'created_at']


class CommuneSerializer(serializers.ModelSerializer):
    class Meta:
        model = Commune
        fields = ['id', 'name', 'code', 'boundary']


class ZoneInterventionSerializer(serializers.ModelSerializer):
    commune_name = serializers.CharField(source='commune.name', read_only=True)
    
    class Meta:
        model = ZoneIntervention
        fields = ['id', 'name', 'commune', 'commune_name', 'geometry', 'description']


class PointCollecteSerializer(serializers.ModelSerializer):
    commune_name = serializers.CharField(source='commune.name', read_only=True)
    location_lat = serializers.SerializerMethodField()
    location_lng = serializers.SerializerMethodField()
    
    class Meta:
        model = PointCollecte
        fields = [
            'id', 'code', 'name', 'location', 'location_lat', 'location_lng',
            'commune', 'commune_name', 'type_dechet', 'capacity_kg', 
            'is_active', 'last_collected_at', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_location_lat(self, obj):
        return obj.latitude
    
    def get_location_lng(self, obj):
        return obj.longitude


class ZoneInondableSerializer(serializers.ModelSerializer):
    commune_name = serializers.CharField(source='commune.name', read_only=True)
    
    class Meta:
        model = ZoneInondable
        fields = ['id', 'name', 'area', 'risk_level', 'commune', 'commune_name']


class DechargeSerializer(serializers.ModelSerializer):
    commune_name = serializers.CharField(source='commune.name', read_only=True)
    discovered_by_name = serializers.CharField(source='discovered_by.username', read_only=True)
    location_lat = serializers.SerializerMethodField()
    location_lng = serializers.SerializerMethodField()
    
    class Meta:
        model = Decharge
        fields = [
            'id', 'name', 'status', 'location', 'location_lat', 'location_lng',
            'commune', 'commune_name', 'discovered_by', 'discovered_by_name',
            'reported_at', 'is_cleaned'
        ]
        read_only_fields = ['id', 'reported_at']
    
    def get_location_lat(self, obj):
        return obj.latitude
    
    def get_location_lng(self, obj):
        return obj.longitude


class VehicleSerializer(serializers.ModelSerializer):
    driver_name = serializers.CharField(source='driver.username', read_only=True)
    
    class Meta:
        model = Vehicle
        fields = [
            'id', 'identifier', 'vehicle_type', 'capacity_kg', 'company',
            'driver', 'driver_name', 'active', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class VehiclePositionSerializer(serializers.ModelSerializer):
    vehicle_identifier = serializers.CharField(source='vehicle.identifier', read_only=True)
    location_lat = serializers.SerializerMethodField()
    location_lng = serializers.SerializerMethodField()
    
    class Meta:
        model = VehiclePosition
        fields = [
            'id', 'vehicle', 'vehicle_identifier', 'location', 'location_lat', 'location_lng',
            'speed', 'heading', 'recorded_at', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_location_lat(self, obj):
        return obj.latitude
    
    def get_location_lng(self, obj):
        return obj.longitude


class MissionSerializer(serializers.ModelSerializer):
    assigned_to_name = serializers.CharField(source='assigned_to.username', read_only=True)
    vehicle_identifier = serializers.CharField(source='vehicle.identifier', read_only=True)
    zone_name = serializers.CharField(source='zone.name', read_only=True)
    
    class Meta:
        model = Mission
        fields = [
            'id', 'title', 'description', 'assigned_to', 'assigned_to_name',
            'vehicle', 'vehicle_identifier', 'zone', 'zone_name', 'status',
            'scheduled_at', 'started_at', 'ended_at', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']


class CollecteSerializer(serializers.ModelSerializer):
    mission_title = serializers.CharField(source='mission.title', read_only=True)
    point_name = serializers.CharField(source='point.name', read_only=True)
    collected_by_name = serializers.CharField(source='collected_by.username', read_only=True)
    vehicle_identifier = serializers.CharField(source='vehicle.identifier', read_only=True)
    location_lat = serializers.SerializerMethodField()
    location_lng = serializers.SerializerMethodField()
    
    class Meta:
        model = Collecte
        fields = [
            'id', 'mission', 'mission_title', 'point', 'point_name',
            'collected_by', 'collected_by_name', 'vehicle', 'vehicle_identifier',
            'waste_type', 'weight_kg', 'location', 'location_lat', 'location_lng',
            'collected_at', 'photo', 'anomaly', 'is_synced', 'created_at'
        ]
        read_only_fields = ['id', 'created_at']
    
    def get_location_lat(self, obj):
        return obj.latitude
    
    def get_location_lng(self, obj):
        return obj.longitude


class AnomalieSerializer(serializers.ModelSerializer):
    reported_by_name = serializers.CharField(source='reported_by.username', read_only=True)
    location_lat = serializers.SerializerMethodField()
    location_lng = serializers.SerializerMethodField()
    
    class Meta:
        model = Anomalie
        fields = [
            'id', 'type', 'description', 'location', 'location_lat', 'location_lng',
            'reported_by', 'reported_by_name', 'status', 'photo', 'reported_at'
        ]
        read_only_fields = ['id', 'reported_at']
    
    def get_location_lat(self, obj):
        return obj.latitude
    
    def get_location_lng(self, obj):
        return obj.longitude


class RapportSerializer(serializers.ModelSerializer):
    generated_by_name = serializers.CharField(source='generated_by.username', read_only=True)
    
    class Meta:
        model = Rapport
        fields = [
            'id', 'type', 'generated_by', 'generated_by_name', 'file',
            'period_start', 'period_end', 'generated_at'
        ]
        read_only_fields = ['id', 'generated_at']


class AuditLogSerializer(serializers.ModelSerializer):
    user_name = serializers.CharField(source='user.username', read_only=True)
    
    class Meta:
        model = AuditLog
        fields = [
            'id', 'user', 'user_name', 'action', 'entity', 'entity_id',
            'timestamp', 'details'
        ]
        read_only_fields = ['id', 'timestamp']


# Serializers pour les données de géolocalisation
class LocationSerializer(serializers.Serializer):
    latitude = serializers.FloatField()
    longitude = serializers.FloatField()
    
    def create(self, validated_data):
        # Version simplifiée sans PostGIS
        return {
            'latitude': validated_data['latitude'],
            'longitude': validated_data['longitude']
        }


# Serializer pour les statistiques
class StatsSerializer(serializers.Serializer):
    total_collectes = serializers.IntegerField()
    total_weight = serializers.FloatField()
    active_vehicles = serializers.IntegerField()
    pending_missions = serializers.IntegerField()
    open_anomalies = serializers.IntegerField()
    communes_count = serializers.IntegerField()
