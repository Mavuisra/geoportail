# -*- coding: utf-8 -*-
from django.db import models
from django.contrib.auth.models import AbstractUser
from django.utils import timezone
from django.conf import settings
import uuid

# Pour la compatibilité avec/sans PostGIS
# Temporairement désactivé pour SQLite
HAS_GEODJANGO = False


# =======================
# 1. UTILISATEURS / ROLES
# =======================

class User(AbstractUser):
    """
    Utilisateur avec rôles pour la plateforme d'assainissement.
    """
    ROLES = (
        ("ADMIN", "Administrateur"),
        ("SUPERVISOR", "Superviseur"),
        ("AGENT", "Agent de terrain"),
        ("PARTNER", "Entreprise partenaire"),
        ("VIEWER", "Visiteur / Lecture seule"),
    )

    role = models.CharField(max_length=20, choices=ROLES, default="AGENT")
    phone = models.CharField(max_length=20, blank=True, null=True)
    organization = models.CharField(max_length=150, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.username} ({self.role})"


# =======================
# 2. ZONES & GÉOGRAPHIE
# =======================

class Commune(models.Model):
    """
    Représente une commune de Kinshasa.
    """
    name = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=20, unique=True)
    # boundary = geomodels.PolygonField(srid=4326, null=True, blank=True)  # Désactivé pour SQLite

    def __str__(self):
        return self.name


class ZoneIntervention(models.Model):
    """
    Zone d'intervention d'une brigade ou entreprise.
    """
    name = models.CharField(max_length=150)
    commune = models.ForeignKey(Commune, on_delete=models.CASCADE, related_name="zones")
    # geometry = geomodels.MultiPolygonField(srid=4326)  # Désactivé pour SQLite
    description = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.name} - {self.commune.name}"


class PointCollecte(models.Model):
    """
    Point fixe de collecte des déchets.
    """
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=150)
    latitude = models.FloatField(null=True, blank=True)  # Remplace PointField
    longitude = models.FloatField(null=True, blank=True)  # Remplace PointField
    commune = models.ForeignKey(Commune, on_delete=models.SET_NULL, null=True)
    type_dechet = models.CharField(max_length=50, blank=True, null=True)
    capacity_kg = models.FloatField(default=0)
    is_active = models.BooleanField(default=True)
    last_collected_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} ({self.code})"


class ZoneInondable(models.Model):
    name = models.CharField(max_length=150)
    # area = geomodels.PolygonField(srid=4326)  # Désactivé pour SQLite
    risk_level = models.IntegerField(default=1)  # 1 à 5
    commune = models.ForeignKey(Commune, on_delete=models.SET_NULL, null=True)

    def __str__(self):
        return f"Zone Inondable {self.name}"


class Decharge(models.Model):
    """
    Décharges légales ou illégales.
    """
    STATUS = (("LEGAL", "Légale"), ("ILLEGAL", "Illégale"))
    name = models.CharField(max_length=150)
    status = models.CharField(max_length=20, choices=STATUS)
    latitude = models.FloatField(null=True, blank=True)  # Remplace PointField
    longitude = models.FloatField(null=True, blank=True)  # Remplace PointField
    commune = models.ForeignKey(Commune, on_delete=models.SET_NULL, null=True)
    discovered_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, blank=True, on_delete=models.SET_NULL)
    reported_at = models.DateTimeField(default=timezone.now)
    is_cleaned = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.name} - {self.status}"


# =======================
# 3. VÉHICULES & TRACKING
# =======================

class Vehicle(models.Model):
    TYPES = (("TRUCK", "Camion"), ("TRICYCLE", "Tricycle"), ("PICKUP", "Pick-up"))
    identifier = models.CharField(max_length=100, unique=True)
    vehicle_type = models.CharField(max_length=20, choices=TYPES)
    capacity_kg = models.FloatField(default=0)
    company = models.CharField(max_length=150, blank=True, null=True)
    driver = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True)
    active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.identifier} ({self.vehicle_type})"


class VehiclePosition(models.Model):
    """
    Position GPS en temps réel d'un véhicule.
    """
    vehicle = models.ForeignKey(Vehicle, on_delete=models.CASCADE, related_name="positions")
    latitude = models.FloatField(null=True, blank=True)  # Remplace PointField
    longitude = models.FloatField(null=True, blank=True)  # Remplace PointField
    speed = models.FloatField(blank=True, null=True)
    heading = models.FloatField(blank=True, null=True)
    recorded_at = models.DateTimeField(default=timezone.now)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        indexes = [models.Index(fields=["latitude", "longitude"])]

    def __str__(self):
        return f"{self.vehicle.identifier} @ {self.recorded_at}"


class VehicleTracking(models.Model):
    """
    Suivi en temps réel des véhicules avec statut de connexion.
    """
    STATUS_CHOICES = (
        ('ONLINE', 'En ligne'),
        ('OFFLINE', 'Hors ligne'),
        ('MOVING', 'En mouvement'),
        ('STOPPED', 'Arrêté'),
        ('MAINTENANCE', 'En maintenance'),
    )
    
    vehicle = models.OneToOneField(Vehicle, on_delete=models.CASCADE, related_name="tracking")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='OFFLINE')
    is_tracking = models.BooleanField(default=False)
    last_position = models.ForeignKey(VehiclePosition, on_delete=models.SET_NULL, null=True, blank=True)
    last_seen = models.DateTimeField(auto_now=True)
    battery_level = models.IntegerField(null=True, blank=True, help_text="Niveau de batterie en %")
    signal_strength = models.IntegerField(null=True, blank=True, help_text="Force du signal en %")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "Suivi de véhicule"
        verbose_name_plural = "Suivis de véhicules"

    def __str__(self):
        return f"Suivi {self.vehicle.identifier} - {self.get_status_display()}"
    
    @property
    def is_online(self):
        """Vérifie si le véhicule est en ligne (vu dans les 5 dernières minutes)"""
        from datetime import timedelta
        return self.last_seen > timezone.now() - timedelta(minutes=5)


# =======================
# 4. MISSIONS & COLLECTES
# =======================

class Mission(models.Model):
    """
    Mission planifiée ou en cours (ex : collecte, inspection, nettoyage).
    """
    STATUS = (
        ("ASSIGNED", "Assignée"),
        ("IN_PROGRESS", "En cours"),
        ("DONE", "Terminée"),
        ("CANCELLED", "Annulée"),
    )
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    title = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    assigned_to = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    vehicle = models.ForeignKey(Vehicle, null=True, blank=True, on_delete=models.SET_NULL)
    zone = models.ForeignKey(ZoneIntervention, null=True, blank=True, on_delete=models.SET_NULL)
    status = models.CharField(max_length=20, choices=STATUS, default="ASSIGNED")
    scheduled_at = models.DateTimeField(null=True, blank=True)
    started_at = models.DateTimeField(null=True, blank=True)
    ended_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Mission {self.title} ({self.status})"


class Collecte(models.Model):
    """
    Collecte de déchets sur le terrain.
    """
    mission = models.ForeignKey(Mission, related_name="collectes", on_delete=models.SET_NULL, null=True, blank=True)
    point = models.ForeignKey(PointCollecte, on_delete=models.SET_NULL, null=True)
    collected_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    vehicle = models.ForeignKey(Vehicle, on_delete=models.SET_NULL, null=True)
    waste_type = models.CharField(max_length=50)  # plastique, organique, etc.
    weight_kg = models.FloatField()
    latitude = models.FloatField(null=True, blank=True)  # Remplace PointField
    longitude = models.FloatField(null=True, blank=True)  # Remplace PointField
    collected_at = models.DateTimeField(default=timezone.now)
    photo = models.ImageField(upload_to='collecte_photos/', null=True, blank=True)
    anomaly = models.TextField(blank=True)
    is_synced = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Collecte {self.id} - {self.waste_type}"


class Anomalie(models.Model):
    """
    Signalement d'un incident ou problème sur le terrain.
    """
    TYPE_CHOICES = (
        ("DECHARGE_ILLICITE", "Décharge illégale"),
        ("BLOCAGE_ROUTE", "Blocage de route"),
        ("ZONE_RISQUE", "Zone à risque"),
        ("AUTRE", "Autre"),
    )
    type = models.CharField(max_length=50, choices=TYPE_CHOICES)
    description = models.TextField()
    latitude = models.FloatField(null=True, blank=True)  # Remplace PointField
    longitude = models.FloatField(null=True, blank=True)  # Remplace PointField
    reported_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    status = models.CharField(max_length=20, default="OPEN")  # OPEN, RESOLVED
    photo = models.ImageField(upload_to="anomalies/", null=True, blank=True)
    reported_at = models.DateTimeField(default=timezone.now)

    def __str__(self):
        return f"{self.type} signalée par {self.reported_by}"


# =======================
# 5. RAPPORTS & JOURNALISATION
# =======================

class Rapport(models.Model):
    """
    Rapport automatique ou manuel généré par le système.
    """
    TYPE = (("DAILY", "Journalier"), ("WEEKLY", "Hebdomadaire"), ("MONTHLY", "Mensuel"))
    type = models.CharField(max_length=20, choices=TYPE)
    generated_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.SET_NULL)
    file = models.FileField(upload_to="rapports/")
    period_start = models.DateField()
    period_end = models.DateField()
    generated_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Rapport {self.type} ({self.period_start} - {self.period_end})"


class AuditLog(models.Model):
    """
    Journal d’audit pour traçabilité (actions importantes).
    """
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True)
    action = models.CharField(max_length=200)
    entity = models.CharField(max_length=100)
    entity_id = models.CharField(max_length=100, blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    details = models.JSONField(default=dict)

    class Meta:
        ordering = ["-timestamp"]

    def __str__(self):
        return f"{self.user} - {self.action}"
