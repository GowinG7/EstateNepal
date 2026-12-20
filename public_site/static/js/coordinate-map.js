(function () {
    function numberFrom(input) {
        if (!input || input.value.trim() === '') return null;
        var value = Number(input.value);
        return Number.isFinite(value) ? value : null;
    }

    function initializeCoordinateMap(mapElement, latitudeInput, longitudeInput, options) {
        if (!mapElement || !latitudeInput || !longitudeInput || typeof L === 'undefined') return null;

        var latitude = numberFrom(latitudeInput);
        var longitude = numberFrom(longitudeInput);
        var hasCoordinates = latitude !== null && longitude !== null;
        var map = L.map(mapElement).setView(
            hasCoordinates ? [latitude, longitude] : [28.2, 84.0],
            hasCoordinates ? 13 : 7
        );
        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            maxZoom: 19,
            attribution: '&copy; OpenStreetMap contributors'
        }).addTo(map);

        var marker = hasCoordinates ? L.marker([latitude, longitude]).addTo(map) : null;
        var radiusCircle = null;
        var radiusInput = options.radiusInput;

        function updateRadiusCircle() {
            if (!radiusInput || !marker) return;
            var radius = Number(radiusInput.value);
            if (!Number.isFinite(radius) || radius <= 0) return;
            if (radiusCircle) map.removeLayer(radiusCircle);
            radiusCircle = L.circle(marker.getLatLng(), {
                radius: radius * 1000,
                color: '#0f766e',
                fillOpacity: 0.08
            }).addTo(map);
        }

        function setCoordinates(latLng) {
            latitudeInput.value = latLng.lat.toFixed(6);
            longitudeInput.value = latLng.lng.toFixed(6);
            if (marker) marker.setLatLng(latLng);
            else marker = L.marker(latLng).addTo(map);
            updateRadiusCircle();
        }

        map.on('click', function (event) {
            setCoordinates(event.latlng);
        });

        [latitudeInput, longitudeInput].forEach(function (input) {
            input.addEventListener('change', function () {
                var nextLatitude = numberFrom(latitudeInput);
                var nextLongitude = numberFrom(longitudeInput);
                if (nextLatitude === null || nextLongitude === null) return;
                var point = L.latLng(nextLatitude, nextLongitude);
                if (marker) marker.setLatLng(point);
                else marker = L.marker(point).addTo(map);
                map.setView(point, Math.max(map.getZoom(), 13));
                updateRadiusCircle();
            });
        });

        if (radiusInput) {
            radiusInput.addEventListener('change', updateRadiusCircle);
            updateRadiusCircle();
        }

        if (options.locationButton) {
            options.locationButton.addEventListener('click', function () {
                if (!navigator.geolocation) {
                    window.alert('Location detection is not supported by this browser.');
                    return;
                }
                navigator.geolocation.getCurrentPosition(
                    function (position) {
                        var point = L.latLng(position.coords.latitude, position.coords.longitude);
                        setCoordinates(point);
                        map.setView(point, 13);
                    },
                    function () {
                        window.alert('Could not access your location. You can still choose a point on the map.');
                    }
                );
            });
        }

        window.setTimeout(function () {
            map.invalidateSize();
        }, 0);
        return map;
    }

    document.addEventListener('DOMContentLoaded', function () {
        initializeCoordinateMap(
            document.getElementById('search-coordinate-map'),
            document.getElementById('search-latitude'),
            document.getElementById('search-longitude'),
            {
                radiusInput: document.getElementById('search-radius'),
                locationButton: document.getElementById('search-use-location')
            }
        );
        initializeCoordinateMap(
            document.getElementById('property-coordinate-map'),
            document.getElementById('id_latitude'),
            document.getElementById('id_longitude'),
            {}
        );
    });
})();
