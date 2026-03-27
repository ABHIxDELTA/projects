var defaultLat = 10.8505;
var defaultLng = 76.2711;
var defaultZoom = 7;

var urlParams = new URLSearchParams(window.location.search);
var focusLat = parseFloat(urlParams.get('lat'));
var focusLng = parseFloat(urlParams.get('lng'));

var hasFocusLocation = !isNaN(focusLat) && !isNaN(focusLng);

var map = L.map('map').setView(
    hasFocusLocation ? [focusLat, focusLng] : [defaultLat, defaultLng],
    hasFocusLocation ? 13 : defaultZoom
);

L.tileLayer('https://{s}.tile.thunderforest.com/transport/{z}/{x}/{y}.png?apikey=0f045510c1df45259b9d6ccddacf2014', {
    subdomains: ['a', 'b', 'c'],
    maxZoom: 19,
    attribution: '&copy; OpenStreetMap contributors'
}).addTo(map);


// click on map → redirect to createpost page
map.on('click', function(e) {
    var lat = e.latlng.lat;
    var lng = e.latlng.lng;

    var marker = L.marker([lat, lng]).addTo(map);
    marker.bindPopup(
        "Selected location<br>Lat: " + lat + "<br>Lng: " + lng
    ).openPopup();

    setTimeout(function() {
        window.location.href = `/createpost/?lat=${lat}&lng=${lng}`;
    }, 1000);
});


// load saved posts from database
fetch('/api/posts/')
    .then(response => response.json())
    .then(data => {
        let focusedMarker = null;

        data.posts.forEach(post => {
            if (!post.latitude || !post.longitude) {
                return;
            }

            let marker;

            if (post.image_url) {
                const photoIcon = L.divIcon({
                    className: 'custom-photo-icon',
                    html: `
                        <div class="photo-marker-wrapper">
                            <img src="${post.image_url}" alt="${post.title}">
                        </div>
                    `,
                    iconSize: [35, 35],
                    iconAnchor: [17, 17],
                    popupAnchor: [0, -20]
                });

                marker = L.marker([post.latitude, post.longitude], { icon: photoIcon }).addTo(map);
            } else {
                marker = L.marker([post.latitude, post.longitude]).addTo(map);
            }

            marker.bindPopup(`
                <div style="width: 200px;">
                    <b>${post.title}</b><br><br>
                    <p style="margin: 0 0 8px 0;">${post.description}</p>
                    ${post.image_url ? `<img src="${post.image_url}" width="100%" style="height:120px; object-fit:cover; border-radius:10px;">` : ''}
                    <br><small>${post.location_name ? post.location_name : ''}</small>
                </div>
            `);

            if (hasFocusLocation) {
                var postLat = parseFloat(post.latitude);
                var postLng = parseFloat(post.longitude);

                if (
                    Math.abs(postLat - focusLat) < 0.0001 &&
                    Math.abs(postLng - focusLng) < 0.0001
                ) {
                    focusedMarker = marker;
                }
            }
        });

        if (focusedMarker) {
            focusedMarker.openPopup();
        } else if (hasFocusLocation) {
            map.setView([focusLat, focusLng], 13);

            L.marker([focusLat, focusLng])
                .addTo(map)
                .bindPopup("Selected location")
                .openPopup();
        }
    })
    .catch(error => {
        console.error('Error loading posts:', error);
    });
    




     const map = L.map('map').setView([10.8505, 76.2711], 7); // Kerala example

        L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
            attribution: '© OpenStreetMap contributors'
        }).addTo(map);

        let markers = [];

        function clearMarkers() {
            markers.forEach(marker => map.removeLayer(marker));
            markers = [];
        }

        function renderMarkers(posts) {
            clearMarkers();

            if (posts.length === 0) {
                alert("No matching posts found");
                return;
            }

            posts.forEach(post => {
                const marker = L.marker([post.latitude, post.longitude]).addTo(map)
                    .bindPopup(`
                        <b>${post.title}</b><br>
                        <b>Location:</b> ${post.location_name || "Unknown"}<br>
                        ${post.description}
                    `);

                markers.push(marker);
            });

            map.setView([posts[0].latitude, posts[0].longitude], 10);
        }

        function searchPosts() {
            const q = document.getElementById('searchInput').value;

            fetch(`/search-posts-api/?q=${encodeURIComponent(q)}`)
                .then(response => response.json())
                .then(data => {
                    renderMarkers(data.results);
                });
        }

        function loadAllPosts() {
            fetch(`/search-posts-api/`)
                .then(response => response.json())
                .then(data => {
                    renderMarkers(data.results);
                });
        }

        loadAllPosts();