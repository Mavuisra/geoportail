/* =======================
   JAVASCRIPT PRINCIPAL
   ======================= */

// Configuration globale
const CONFIG = {
    API_BASE_URL: '/api/',
    MAP_CENTER: [-4.4419, 15.2663], // Kinshasa
    MAP_ZOOM: 10,
    UPDATE_INTERVAL: 30000, // 30 secondes
};

// Variables globales
let currentMap = null;
let updateInterval = null;

// =======================
// FONCTIONS UTILITAIRES
// =======================

/**
 * Affiche une notification toast
 */
function showToast(message, type = 'info') {
    const toastContainer = document.getElementById('toast-container') || createToastContainer();
    
    const toast = document.createElement('div');
    toast.className = `toast align-items-center text-white bg-${type} border-0`;
    toast.setAttribute('role', 'alert');
    toast.innerHTML = `
        <div class="d-flex">
            <div class="toast-body">${message}</div>
            <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
        </div>
    `;
    
    toastContainer.appendChild(toast);
    
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();
    
    // Supprimer le toast après fermeture
    toast.addEventListener('hidden.bs.toast', () => {
        toast.remove();
    });
}

/**
 * Crée le conteneur de toasts s'il n'existe pas
 */
function createToastContainer() {
    const container = document.createElement('div');
    container.id = 'toast-container';
    container.className = 'toast-container position-fixed top-0 end-0 p-3';
    container.style.zIndex = '9999';
    document.body.appendChild(container);
    return container;
}

/**
 * Formate une date pour l'affichage
 */
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('fr-FR', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Formate un nombre avec des espaces comme séparateurs de milliers
 */
function formatNumber(number) {
    return new Intl.NumberFormat('fr-FR').format(number);
}

/**
 * Valide une adresse email
 */
function isValidEmail(email) {
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return emailRegex.test(email);
}

/**
 * Valide un numéro de téléphone
 */
function isValidPhone(phone) {
    const phoneRegex = /^[\+]?[0-9\s\-\(\)]{8,}$/;
    return phoneRegex.test(phone);
}

// =======================
// GESTION DES FORMULAIRES
// =======================

/**
 * Initialise la validation des formulaires
 */
function initFormValidation() {
    const forms = document.querySelectorAll('.needs-validation');
    
    forms.forEach(form => {
        form.addEventListener('submit', event => {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        });
    });
}

/**
 * Soumet un formulaire via AJAX
 */
function submitFormAjax(form, successCallback, errorCallback) {
    const formData = new FormData(form);
    const url = form.action || window.location.href;
    const method = form.method || 'POST';
    
    fetch(url, {
        method: method,
        body: formData,
        headers: {
            'X-CSRFToken': getCSRFToken()
        }
    })
    .then(response => response.json())
    .then(data => {
        if (data.success || data.status === 'success') {
            successCallback(data);
        } else {
            errorCallback(data);
        }
    })
    .catch(error => {
        console.error('Erreur:', error);
        errorCallback({ error: 'Erreur de connexion' });
    });
}

/**
 * Récupère le token CSRF
 */
function getCSRFToken() {
    const token = document.querySelector('[name=csrfmiddlewaretoken]');
    return token ? token.value : '';
}

// =======================
// GESTION DE LA CARTE
// =======================

/**
 * Initialise la carte Leaflet
 */
function initMap(containerId = 'map', options = {}) {
    const defaultOptions = {
        center: CONFIG.MAP_CENTER,
        zoom: CONFIG.MAP_ZOOM,
        zoomControl: true,
        attributionControl: true
    };
    
    const mapOptions = { ...defaultOptions, ...options };
    
    currentMap = L.map(containerId, mapOptions);
    
    // Ajouter les tuiles
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors',
        maxZoom: 19
    }).addTo(currentMap);
    
    return currentMap;
}

/**
 * Ajoute un marqueur à la carte
 */
function addMarker(map, lat, lng, options = {}) {
    const defaultOptions = {
        icon: L.divIcon({
            className: 'custom-div-icon',
            html: '<div class="marker-icon"><i class="fas fa-map-marker-alt"></i></div>',
            iconSize: [30, 30],
            iconAnchor: [15, 30]
        })
    };
    
    const markerOptions = { ...defaultOptions, ...options };
    return L.marker([lat, lng], markerOptions).addTo(map);
}

/**
 * Centre la carte sur une position
 */
function centerMapOnPosition(map, lat, lng, zoom = 15) {
    map.setView([lat, lng], zoom);
}

/**
 * Récupère la position actuelle de l'utilisateur
 */
function getCurrentPosition(callback, errorCallback) {
    if (!navigator.geolocation) {
        errorCallback('Géolocalisation non supportée');
        return;
    }
    
    navigator.geolocation.getCurrentPosition(
        position => {
            callback({
                lat: position.coords.latitude,
                lng: position.coords.longitude,
                accuracy: position.coords.accuracy
            });
        },
        error => {
            let message = 'Erreur de géolocalisation';
            switch(error.code) {
                case error.PERMISSION_DENIED:
                    message = 'Permission de géolocalisation refusée';
                    break;
                case error.POSITION_UNAVAILABLE:
                    message = 'Position non disponible';
                    break;
                case error.TIMEOUT:
                    message = 'Timeout de géolocalisation';
                    break;
            }
            errorCallback(message);
        },
        {
            enableHighAccuracy: true,
            timeout: 10000,
            maximumAge: 300000
        }
    );
}

// =======================
// GESTION DES DONNÉES
// =======================

/**
 * Effectue une requête API
 */
async function apiRequest(endpoint, options = {}) {
    const url = CONFIG.API_BASE_URL + endpoint;
    const defaultOptions = {
        headers: {
            'Content-Type': 'application/json',
            'X-CSRFToken': getCSRFToken()
        }
    };
    
    const requestOptions = { ...defaultOptions, ...options };
    
    try {
        const response = await fetch(url, requestOptions);
        
        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }
        
        return await response.json();
    } catch (error) {
        console.error('Erreur API:', error);
        throw error;
    }
}

/**
 * Met à jour les statistiques en temps réel
 */
function updateStats() {
    apiRequest('stats/')
        .then(data => {
            updateStatsDisplay(data);
        })
        .catch(error => {
            console.error('Erreur lors de la mise à jour des stats:', error);
        });
}

/**
 * Met à jour l'affichage des statistiques
 */
function updateStatsDisplay(stats) {
    const elements = {
        'total_collectes': document.querySelector('[data-stat="total_collectes"]'),
        'total_weight': document.querySelector('[data-stat="total_weight"]'),
        'active_vehicles': document.querySelector('[data-stat="active_vehicles"]'),
        'pending_missions': document.querySelector('[data-stat="pending_missions"]'),
        'open_anomalies': document.querySelector('[data-stat="open_anomalies"]'),
        'communes_count': document.querySelector('[data-stat="communes_count"]')
    };
    
    Object.keys(elements).forEach(key => {
        const element = elements[key];
        if (element && stats[key] !== undefined) {
            const value = key === 'total_weight' ? 
                formatNumber(stats[key]) + ' kg' : 
                formatNumber(stats[key]);
            element.textContent = value;
        }
    });
}

// =======================
// GESTION DES MISSIONS
// =======================

/**
 * Démarre une mission
 */
function startMission(missionId) {
    if (!confirm('Êtes-vous sûr de vouloir démarrer cette mission ?')) {
        return;
    }
    
    apiRequest(`missions/${missionId}/start/`, {
        method: 'POST'
    })
    .then(data => {
        showToast('Mission démarrée avec succès !', 'success');
        setTimeout(() => location.reload(), 1000);
    })
    .catch(error => {
        showToast('Erreur lors du démarrage de la mission', 'danger');
    });
}

/**
 * Termine une mission
 */
function completeMission(missionId) {
    if (!confirm('Êtes-vous sûr de vouloir terminer cette mission ?')) {
        return;
    }
    
    apiRequest(`missions/${missionId}/complete/`, {
        method: 'POST'
    })
    .then(data => {
        showToast('Mission terminée avec succès !', 'success');
        setTimeout(() => location.reload(), 1000);
    })
    .catch(error => {
        showToast('Erreur lors de la finalisation de la mission', 'danger');
    });
}

// =======================
// GESTION DES ANOMALIES
// =======================

/**
 * Signale une anomalie
 */
function reportAnomaly(formData) {
    apiRequest('anomaly/report/', {
        method: 'POST',
        body: formData
    })
    .then(data => {
        showToast('Anomalie signalée avec succès !', 'success');
        // Fermer le modal
        const modal = bootstrap.Modal.getInstance(document.getElementById('reportAnomalyModal'));
        if (modal) modal.hide();
        // Recharger la page
        setTimeout(() => location.reload(), 1000);
    })
    .catch(error => {
        showToast('Erreur lors du signalement de l\'anomalie', 'danger');
    });
}

// =======================
// GESTION DES VÉHICULES
// =======================

/**
 * Met à jour la position d'un véhicule
 */
function updateVehiclePosition(vehicleId, lat, lng, speed = 0, heading = 0) {
    const data = {
        vehicle_id: vehicleId,
        latitude: lat,
        longitude: lng,
        speed: speed,
        heading: heading
    };
    
    apiRequest('vehicle/position/', {
        method: 'POST',
        body: JSON.stringify(data)
    })
    .then(response => {
        console.log('Position mise à jour:', response);
    })
    .catch(error => {
        console.error('Erreur mise à jour position:', error);
    });
}

// =======================
// INITIALISATION
// =======================

/**
 * Initialise l'application
 */
function initApp() {
    // Initialiser la validation des formulaires
    initFormValidation();
    
    // Créer le conteneur de toasts
    createToastContainer();
    
    // Démarrer la mise à jour automatique des stats
    if (document.querySelector('[data-stat]')) {
        updateStats();
        updateInterval = setInterval(updateStats, CONFIG.UPDATE_INTERVAL);
    }
    
    // Initialiser les tooltips Bootstrap
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Initialiser les popovers Bootstrap
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
    
    console.log('Application GeoPortail initialisée');
}

// =======================
// GESTION DES ERREURS
// =======================

/**
 * Gestionnaire d'erreurs global
 */
window.addEventListener('error', function(event) {
    console.error('Erreur JavaScript:', event.error);
    showToast('Une erreur inattendue s\'est produite', 'danger');
});

/**
 * Gestionnaire pour les promesses rejetées
 */
window.addEventListener('unhandledrejection', function(event) {
    console.error('Promesse rejetée:', event.reason);
    showToast('Erreur de connexion', 'danger');
});

// =======================
// EXPORT DES FONCTIONS
// =======================

// Exporter les fonctions principales pour utilisation globale
window.GeoPortail = {
    showToast,
    formatDate,
    formatNumber,
    initMap,
    addMarker,
    centerMapOnPosition,
    getCurrentPosition,
    apiRequest,
    updateStats,
    startMission,
    completeMission,
    reportAnomaly,
    updateVehiclePosition,
    initApp
};

// Initialiser l'application quand le DOM est chargé
document.addEventListener('DOMContentLoaded', initApp);






