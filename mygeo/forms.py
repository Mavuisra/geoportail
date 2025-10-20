# -*- coding: utf-8 -*-
from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.gis.forms import PointField
from .models import (
    User, Commune, ZoneIntervention, PointCollecte, ZoneInondable, Decharge,
    Vehicle, Mission, Collecte, Anomalie
)


class CustomUserCreationForm(UserCreationForm):
    """Formulaire de création d'utilisateur personnalisé"""
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=False)
    organization = forms.CharField(max_length=150, required=False)
    role = forms.ChoiceField(choices=User.ROLES, initial='AGENT')

    class Meta:
        model = User
        fields = ('username', 'email', 'first_name', 'last_name', 'role', 'phone', 'organization')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.phone = self.cleaned_data['phone']
        user.organization = self.cleaned_data['organization']
        user.role = self.cleaned_data['role']
        if commit:
            user.save()
        return user


class CommuneForm(forms.ModelForm):
    """Formulaire pour les communes"""
    class Meta:
        model = Commune
        fields = ['name', 'code', 'boundary']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control'}),
        }


class ZoneInterventionForm(forms.ModelForm):
    """Formulaire pour les zones d'intervention"""
    class Meta:
        model = ZoneIntervention
        fields = ['name', 'commune', 'geometry', 'description']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'commune': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class PointCollecteForm(forms.ModelForm):
    """Formulaire pour les points de collecte"""
    class Meta:
        model = PointCollecte
        fields = [
            'code', 'name', 'location', 'commune', 'type_dechet', 
            'capacity_kg', 'is_active'
        ]
        widgets = {
            'code': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'commune': forms.Select(attrs={'class': 'form-control'}),
            'type_dechet': forms.TextInput(attrs={'class': 'form-control'}),
            'capacity_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class ZoneInondableForm(forms.ModelForm):
    """Formulaire pour les zones inondables"""
    class Meta:
        model = ZoneInondable
        fields = ['name', 'area', 'risk_level', 'commune']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'commune': forms.Select(attrs={'class': 'form-control'}),
            'risk_level': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 5}),
        }


class DechargeForm(forms.ModelForm):
    """Formulaire pour les décharges"""
    class Meta:
        model = Decharge
        fields = ['name', 'status', 'location', 'commune', 'is_cleaned']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'commune': forms.Select(attrs={'class': 'form-control'}),
            'is_cleaned': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class VehicleForm(forms.ModelForm):
    """Formulaire pour les véhicules"""
    class Meta:
        model = Vehicle
        fields = [
            'identifier', 'vehicle_type', 'capacity_kg', 'company', 'driver', 'active'
        ]
        widgets = {
            'identifier': forms.TextInput(attrs={'class': 'form-control'}),
            'vehicle_type': forms.Select(attrs={'class': 'form-control'}),
            'capacity_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'company': forms.TextInput(attrs={'class': 'form-control'}),
            'driver': forms.Select(attrs={'class': 'form-control'}),
            'active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class MissionForm(forms.ModelForm):
    """Formulaire pour les missions"""
    class Meta:
        model = Mission
        fields = [
            'title', 'description', 'assigned_to', 'vehicle', 'zone', 
            'status', 'scheduled_at'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'assigned_to': forms.Select(attrs={'class': 'form-control'}),
            'vehicle': forms.Select(attrs={'class': 'form-control'}),
            'zone': forms.Select(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
            'scheduled_at': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        }


class CollecteForm(forms.ModelForm):
    """Formulaire pour les collectes"""
    class Meta:
        model = Collecte
        fields = [
            'mission', 'point', 'vehicle', 'waste_type', 'weight_kg', 
            'location', 'photo', 'anomaly'
        ]
        widgets = {
            'mission': forms.Select(attrs={'class': 'form-control'}),
            'point': forms.Select(attrs={'class': 'form-control'}),
            'vehicle': forms.Select(attrs={'class': 'form-control'}),
            'waste_type': forms.TextInput(attrs={'class': 'form-control'}),
            'weight_kg': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
            'anomaly': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class AnomalieForm(forms.ModelForm):
    """Formulaire pour les anomalies"""
    class Meta:
        model = Anomalie
        fields = ['type', 'description', 'location', 'photo', 'status']
        widgets = {
            'type': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'photo': forms.FileInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-control'}),
        }


class MissionFilterForm(forms.Form):
    """Formulaire de filtrage des missions"""
    STATUS_CHOICES = [('', 'Tous les statuts')] + list(Mission.STATUS)
    
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    assigned_to = forms.ModelChoiceField(
        queryset=User.objects.filter(role__in=['AGENT', 'SUPERVISOR']),
        required=False,
        empty_label="Tous les agents",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    zone = forms.ModelChoiceField(
        queryset=ZoneIntervention.objects.all(),
        required=False,
        empty_label="Toutes les zones",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )


class CollecteFilterForm(forms.Form):
    """Formulaire de filtrage des collectes"""
    waste_type = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Type de déchet'})
    )
    
    collected_by = forms.ModelChoiceField(
        queryset=User.objects.filter(role__in=['AGENT', 'SUPERVISOR']),
        required=False,
        empty_label="Tous les agents",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    commune = forms.ModelChoiceField(
        queryset=Commune.objects.all(),
        required=False,
        empty_label="Toutes les communes",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )


class AnomalieFilterForm(forms.Form):
    """Formulaire de filtrage des anomalies"""
    TYPE_CHOICES = [('', 'Tous les types')] + list(Anomalie.TYPE_CHOICES)
    STATUS_CHOICES = [('', 'Tous les statuts'), ('OPEN', 'Ouvertes'), ('RESOLVED', 'Résolues')]
    
    type = forms.ChoiceField(
        choices=TYPE_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    status = forms.ChoiceField(
        choices=STATUS_CHOICES,
        required=False,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    reported_by = forms.ModelChoiceField(
        queryset=User.objects.all(),
        required=False,
        empty_label="Tous les utilisateurs",
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    
    date_from = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )
    
    date_to = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )


class QuickAnomalieForm(forms.ModelForm):
    """Formulaire rapide pour signaler une anomalie (mobile)"""
    latitude = forms.FloatField(widget=forms.HiddenInput())
    longitude = forms.FloatField(widget=forms.HiddenInput())
    
    class Meta:
        model = Anomalie
        fields = ['type', 'description', 'photo']
        widgets = {
            'type': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Décrivez l\'anomalie...'}),
            'photo': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
        }
    
    def save(self, commit=True):
        anomalie = super().save(commit=False)
        lat = self.cleaned_data['latitude']
        lng = self.cleaned_data['longitude']
        from django.contrib.gis.geos import Point
        anomalie.location = Point(lng, lat)
        if commit:
            anomalie.save()
        return anomalie






