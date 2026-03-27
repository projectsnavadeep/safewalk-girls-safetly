/**
 * SafeWalk – Live Tracking Logic
 * Polling for location updates via tracking token and updating Leaflet map.
 */

let map;
let marker;
let lastUpdate = 0;

function initLiveMap() {
    // Default center (can be updated once we get first coordinate)
    map = L.map('map').setView([0, 0], 2);

    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
        attribution: '© OpenStreetMap contributors'
    }).addTo(map);

    startPolling();
}

async function startPolling() {
    updateLocation();
    setInterval(updateLocation, 10000); // Update every 10 seconds
}

async function updateLocation() {
    try {
        const response = await fetch(`/api/location/live/${TRACKING_TOKEN}`);
        const data = await response.json();

        if (data.location) {
            const { latitude, longitude, recorded_at } = data.location;
            const latlng = [latitude, longitude];

            if (!marker) {
                marker = L.marker(latlng).addTo(map);
                map.setView(latlng, 15);
                document.getElementById('statusText').textContent = "Tracking active. User is moving.";
            } else {
                marker.setLatLng(latlng);
                // Only pan if user moves significantly or if we want to follow closely
                map.panTo(latlng);
            }

            document.getElementById('lastUpdated').textContent = `Last updated: ${new Date(recorded_at).toLocaleTimeString()}`;
        } else if (data.message) {
            document.getElementById('statusText').textContent = data.message;
        }
    } catch (err) {
        console.error('Failed to fetch live location:', err);
        document.getElementById('statusText').textContent = "Connection error. Retrying...";
    }
}

document.addEventListener('DOMContentLoaded', initLiveMap);
