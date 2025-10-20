from django.contrib import admin
# from django.contrib.gis.admin import OSMGeoAdmin  # Désactivé pour SQLite
from .models import (
    User, Commune, ZoneIntervention, PointCollecte, ZoneInondable, Decharge,
    Vehicle, VehiclePosition, Mission, Collecte, Anomalie, Rapport, AuditLog
)


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'role', 'organization', 'is_active', 'created_at')
    list_filter = ('role', 'is_active', 'created_at')
    search_fields = ('username', 'email', 'organization')
    ordering = ('-created_at',)


@admin.register(Commune)
class CommuneAdmin(admin.ModelAdmin):
    list_display = ('name', 'code')
    search_fields = ('name', 'code')


@admin.register(ZoneIntervention)
class ZoneInterventionAdmin(admin.ModelAdmin):
    list_display = ('name', 'commune', 'description')
    list_filter = ('commune',)
    search_fields = ('name', 'commune__name')


@admin.register(PointCollecte)
class PointCollecteAdmin(admin.ModelAdmin):
    list_display = ('name', 'code', 'commune', 'type_dechet', 'capacity_kg', 'is_active', 'last_collected_at')
    list_filter = ('commune', 'type_dechet', 'is_active')
    search_fields = ('name', 'code', 'commune__name')


@admin.register(ZoneInondable)
class ZoneInondableAdmin(admin.ModelAdmin):
    list_display = ('name', 'commune', 'risk_level')
    list_filter = ('commune', 'risk_level')
    search_fields = ('name', 'commune__name')


@admin.register(Decharge)
class DechargeAdmin(admin.ModelAdmin):
    list_display = ('name', 'status', 'commune', 'discovered_by', 'reported_at', 'is_cleaned')
    list_filter = ('status', 'commune', 'is_cleaned', 'reported_at')
    search_fields = ('name', 'commune__name', 'discovered_by__username')


@admin.register(Vehicle)
class VehicleAdmin(admin.ModelAdmin):
    list_display = ('identifier', 'vehicle_type', 'capacity_kg', 'company', 'driver', 'active')
    list_filter = ('vehicle_type', 'active', 'company')
    search_fields = ('identifier', 'company', 'driver__username')
    ordering = ('-created_at',)


@admin.register(VehiclePosition)
class VehiclePositionAdmin(admin.ModelAdmin):
    list_display = ('vehicle', 'recorded_at', 'speed', 'heading')
    list_filter = ('vehicle', 'recorded_at')
    search_fields = ('vehicle__identifier',)


@admin.register(Mission)
class MissionAdmin(admin.ModelAdmin):
    list_display = ('title', 'assigned_to', 'vehicle', 'zone', 'status', 'scheduled_at', 'created_at')
    list_filter = ('status', 'zone__commune', 'scheduled_at', 'created_at')
    search_fields = ('title', 'assigned_to__username', 'vehicle__identifier')
    ordering = ('-created_at',)


@admin.register(Collecte)
class CollecteAdmin(admin.ModelAdmin):
    list_display = ('mission', 'point', 'collected_by', 'vehicle', 'waste_type', 'weight_kg', 'collected_at')
    list_filter = ('waste_type', 'collected_at', 'is_synced')
    search_fields = ('mission__title', 'point__name', 'collected_by__username')


@admin.register(Anomalie)
class AnomalieAdmin(admin.ModelAdmin):
    list_display = ('type', 'reported_by', 'status', 'reported_at')
    list_filter = ('type', 'status', 'reported_at')
    search_fields = ('type', 'reported_by__username', 'description')


@admin.register(Rapport)
class RapportAdmin(admin.ModelAdmin):
    list_display = ('type', 'generated_by', 'period_start', 'period_end', 'generated_at')
    list_filter = ('type', 'generated_at')
    search_fields = ('generated_by__username',)
    ordering = ('-generated_at',)


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'action', 'entity', 'entity_id', 'timestamp')
    list_filter = ('entity', 'timestamp')
    search_fields = ('user__username', 'action', 'entity')
    ordering = ('-timestamp',)
    readonly_fields = ('timestamp',)
