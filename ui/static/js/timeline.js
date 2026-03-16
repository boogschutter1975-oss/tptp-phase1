/**
 * TPTP Timeline Viewer JavaScript
 * Handles timeline visualization, map integration, filters, and event details
 */

// Global variables
let timeline = null;
let map = null;
let eventMap = null;
let currentView = 'timeline';
let currentZoom = 2; // 0=decade, 1=year, 2=month, 3=day
let allEvents = [];
let filteredEvents = [];
let currentEventIndex = 0;
let galleryImages = [];

// Sample data for testing
const sampleEvents = [
 {
 id: 1,
 content: '👶 Born',
 start: '1980-03-15',
 type: 'birth',
 title: 'Birth',
 description: 'Born in Amsterdam, Netherlands',
 location: { lat: 52.3676, lng: 4.9041, address: 'Amsterdam, Netherlands' },
 confidence: 100,
 images: ['https://via.placeholder.com/300x200/FF6B6B/FFFFFF?text=Baby+Photo'],
 context: ['Family record', 'Birth certificate']
 },
 {
 id: 2,
 content: '🏫 Started School',
 start: '1986-09-01',
 type: 'school',
 title: 'Started Primary School',
 description: 'First day at De Regenboog primary school',
 location: { lat: 52.3702, lng: 4.8952, address: 'De Regenboog School, Amsterdam' },
 confidence: 95,
 images: ['https://via.placeholder.com/300x200/4ECDC4/FFFFFF?text=School+Photo'],
 context: ['School records', 'Family photo album']
 },
 {
 id: 3,
 content: '⚽ Football Match',
 start: '1988-05-15',
 type: 'sport',
 title: 'First Football Match',
 description: 'Played first competitive football match for local club',
 location: { lat: 52.3600, lng: 4.8850, address: 'Sportpark Amsterdam' },
 confidence: 75,
 images: ['https://via.placeholder.com/300x200/45B7D1/FFFFFF?text=Football'],
 context: ['Club records', 'Team photo']
 },
 {
 id: 4,
 content: '🎸 Music Lessons',
 start: '1989-09-01',
 end: '1992-06-30',
 type: 'school',
 title: 'Guitar Lessons',
 description: 'Started classical guitar lessons at music school',
 location: { lat: 52.3650, lng: 4.8900, address: 'Amsterdam Music School' },
 confidence: 85,
 images: ['https://via.placeholder.com/300x200/4ECDC4/FFFFFF?text=Guitar'],
 context: ['Music school enrollment']
 },
 {
 id: 5,
 content: '✈️ Family Holiday',
 start: '1990-07-15',
 end: '1990-07-30',
 type: 'travel',
 title: 'Trip to Spain',
 description: 'Family vacation to Costa Brava',
 location: { lat: 41.9794, lng: 2.8214, address: 'Costa Brava, Spain' },
 confidence: 90,
 images: [
 'https://via.placeholder.com/300x200/96CEB4/FFFFFF?text=Beach',
 'https://via.placeholder.com/300x200/96CEB4/FFFFFF?text=Family'
 ],
 context: ['Holiday photos', 'Passport stamps']
 },
 {
 id: 6,
 content: '📸 Efteling Visit',
 start: '1991-08-10',
 type: 'photo',
 title: 'Day at Efteling',
 description: 'Visited Efteling theme park with family',
 location: { lat: 51.6503, lng: 5.0439, address: 'Efteling, Kaatsheuvel' },
 confidence: 70,
 images: ['https://via.placeholder.com/300x200/DDA0DD/FFFFFF?text=Efteling'],
 context: ['Theme park archives', 'Family photos']
 },
 {
 id: 7,
 content: '🏫 High School',
 start: '1992-09-01',
 end: '1998-06-30',
 type: 'school',
 title: 'Secondary Education',
 description: 'Attended VWO at Barlaeus Gymnasium',
 location: { lat: 52.3584, lng: 4.8811, address: 'Barlaeus Gymnasium, Amsterdam' },
 confidence: 98,
 images: ['https://via.placeholder.com/300x200/4ECDC4/FFFFFF?text=High+School'],
 context: ['School records', 'Yearbook']
 },
 {
 id: 8,
 content: '📰 School News',
 start: '1995-03-20',
 type: 'news',
 title: 'Science Competition Winner',
 description: 'Won regional science competition',
 location: { lat: 52.3584, lng: 4.8811, address: 'Barlaeus Gymnasium' },
 confidence: 80,
 images: ['https://via.placeholder.com/300x200/98D8C8/FFFFFF?text=Newspaper'],
 context: ['Local newspaper archive']
 },
 {
 id: 9,
 content: '💼 First Job',
 start: '1998-07-01',
 type: 'work',
 title: 'Started at TechCorp',
 description: 'Junior developer position',
 location: { lat: 52.3400, lng: 4.8700, address: 'TechCorp HQ, Amsterdam' },
 confidence: 95,
 images: ['https://via.placeholder.com/300x200/FFEAA7/333333?text=Office'],
 context: ['Employment records', 'Company newsletter']
 },
 {
 id: 10,
 content: '🏠 Moved House',
 start: '2000-01-15',
 type: 'travel',
 title: 'Moved to Rotterdam',
 description: 'Relocated for new job opportunity',
 location: { lat: 51.9244, lng: 4.4777, address: 'Rotterdam, Netherlands' },
 confidence: 100,
 images: ['https://via.placeholder.com/300x200/96CEB4/FFFFFF?text=New+Home'],
 context: ['Moving records', 'Address change']
 },
 {
 id: 11,
 content: '📸 Marathon',
 start: '2005-04-10',
 type: 'photo',
 title: 'Rotterdam Marathon',
 description: 'Participated in Rotterdam Marathon',
 location: { lat: 51.9244, lng: 4.4777, address: 'Rotterdam Marathon Route' },
 confidence: 65,
 images: [
 'https://via.placeholder.com/300x200/DDA0DD/FFFFFF?text=Marathon+1',
 'https://via.placeholder.com/300x200/DDA0DD/FFFFFF?text=Marathon+2'
 ],
 context: ['Race photos', 'Finish time records']
 },
 {
 id: 12,
 content: '💼 Promotion',
 start: '2010-06-01',
 type: 'work',
 title: 'Senior Developer',
 description: 'Promoted to senior developer role',
 location: { lat: 51.9100, lng: 4.4500, address: 'TechCorp Rotterdam Office' },
 confidence: 90,
 images: ['https://via.placeholder.com/300x200/FFEAA7/333333?text=Promotion'],
 context: ['Company announcement']
 },
 {
 id: 13,
 content: '✈️ World Trip',
 start: '2015-07-01',
 end: '2015-12-31',
 type: 'travel',
 title: 'Sabbatical World Trip',
 description: 'Six-month trip around the world',
 location: { lat: 0, lng: 0, address: 'Multiple countries' },
 confidence: 85,
 images: [
 'https://via.placeholder.com/300x200/96CEB4/FFFFFF?text=Japan',
 'https://via.placeholder.com/300x200/96CEB4/FFFFFF?text=Thailand',
 'https://via.placeholder.com/300x200/96CEB4/FFFFFF?text=Australia'
 ],
 context: ['Travel blog', 'Photo albums']
 },
 {
 id: 14,
 content: '🏠 Current Home',
 start: '2020-03-01',
 type: 'travel',
 title: 'Moved to Current Home',
 description: 'Bought house in The Hague',
 location: { lat: 52.0705, lng: 4.3007, address: 'The Hague, Netherlands' },
 confidence: 100,
 images: ['https://via.placeholder.com/300x200/96CEB4/FFFFFF?text=Home'],
 context: ['Property records']
 },
 {
 id: 15,
 content: '📸 Today',
 start: new Date().toISOString().split('T')[0],
 type: 'photo',
 title: 'Present Day',
 description: 'Current timeline position',
 location: { lat: 52.0705, lng: 4.3007, address: 'The Hague' },
 confidence: 100,
 images: ['https://via.placeholder.com/300x200/DDA0DD/FFFFFF?text=Today'],
 context: ['Current location']
 }
];

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
 initTimeline();
 initMap();
 loadEvents();
 setupEventListeners();
 updateStats();
});

// Initialize Vis.js Timeline
function initTimeline() {
 const container = document.getElementById('visualization');
 
 const options = {
 height: '100%',
 start: '1975-01-01',
 end: '2030-12-31',
 editable: {
 add: false,
 updateTime: true,
 updateGroup: false,
 remove: false
 },
 margin: {
 item: 10,
 axis: 5
 },
 orientation: 'top',
 stack: true,
 showCurrentTime: true,
 zoomMin: 1000 * 60 * 60 * 24, // 1 day
 zoomMax: 1000 * 60 * 60 * 24 * 365 * 50, // 50 years
 template: function(item, element, data) {
 return createEventTemplate(item);
 },
 onSelect: function(properties) {
 if (properties.items.length > 0) {
 const eventId = properties.items[0];
 const event = allEvents.find(e => e.id == eventId);
 if (event) {
 showEventDetails(event);
 }
 }
 }
 };
 
 timeline = new vis.Timeline(container, [], options);
 
 // Set initial zoom level
 updateZoomLevel();
}

// Create HTML template for timeline items
function createEventTemplate(item) {
 const confidenceClass = getConfidenceClass(item.confidence);
 const icon = getEventIcon(item.type);
 
 return `
 <div class="timeline-item ${item.type}">
 <div class="confidence-indicator ${confidenceClass}"></div>
 <span class="item-icon">${icon}</span>
 <span class="item-content">${item.content}</span>
 </div>
 `;
}

// Get confidence class based on score
function getConfidenceClass(confidence) {
 if (confidence >= 80) return 'high';
 if (confidence >= 50) return 'medium';
 return 'low';
}

// Get icon for event type
function getEventIcon(type) {
 const icons = {
 birth: '👶',
 school: '🏫',
 sport: '⚽',
 travel: '✈️',
 work: '💼',
 photo: '📸',
 news: '📰'
 };
 return icons[type] || '📅';
}

// Initialize Leaflet Map
function initMap() {
 // Main map
 map = L.map('map').setView([52.0, 5.0], 7);
 
 L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
 attribution: '© OpenStreetMap contributors'
 }).addTo(map);
 
 // Event detail map (initialized when needed)
}

// Load events from API or sample data
function loadEvents() {
 // Try to load from API first
 fetch('/api/timeline')
 .then(response => {
 if (response.ok) {
 return response.json();
 }
 throw new Error('API not available');
 })
 .then(data => {
 allEvents = data.events || sampleEvents;
 processEvents();
 })
 .catch(error => {
 console.log('Using sample data:', error);
 allEvents = sampleEvents;
 processEvents();
 });
}

// Process and display events
function processEvents() {
 filteredEvents = [...allEvents];
 
 // Convert to Vis.js format
 const timelineData = filteredEvents.map(event => ({
 id: event.id,
 content: event.content,
 start: event.start,
 end: event.end,
 type: event.end ? 'range' : 'point',
 className: event.type,
 title: `${event.title} (${event.confidence}% confidence)`
 }));
 
 // Update timeline
 timeline.setData(timelineData);
 
 // Update map markers
 updateMapMarkers();
 
 // Update stats
 updateStats();
}

// Update map markers
function updateMapMarkers() {
 if (!map) return;
 
 // Clear existing markers
 map.eachLayer(layer => {
 if (layer instanceof L.Marker) {
 map.removeLayer(layer);
 }
 });
 
 // Add markers for events with locations
 const markers = [];
 filteredEvents.forEach(event => {
 if (event.location && event.location.lat && event.location.lng) {
 const marker = L.marker([event.location.lat, event.location.lng])
 .addTo(map)
 .bindPopup(`
 <strong>${event.title}</strong><br>
 ${event.start}<br>
 <em>${event.location.address}</em>
 `);
 
 marker.on('click', () => {
 showEventDetails(event);
 });
 
 markers.push([event.location.lat, event.location.lng]);
 }
 });
 
 // Fit bounds if markers exist
 if (markers.length > 0) {
 map.fitBounds(markers, { padding: [50, 50] });
 }
}

// Show event details in modal
function showEventDetails(event) {
 const modal = document.getElementById('eventModal');
 
 // Set modal content
 document.getElementById('modalTitle').textContent = event.title;
 document.getElementById('modalDescription').textContent = event.description;
 
 // Date badge
 const date = new Date(event.start);
 document.querySelector('.event-date-badge .day').textContent = date.getDate();
 document.querySelector('.event-date-badge .month').textContent = date.toLocaleString('en', { month: 'short' }).toUpperCase();
 document.querySelector('.event-date-badge .year').textContent = date.getFullYear();
 
 // Event type
 const typeIcon = getEventIcon(event.type);
 document.getElementById('modalType').innerHTML = `<i class="fas ${getEventTypeIcon(event.type)}"></i> ${event.type.charAt(0).toUpperCase() + event.type.slice(1)}`;
 
 // Confidence
 const confidenceClass = getConfidenceClass(event.confidence);
 document.getElementById('modalConfidence').innerHTML = `
 <span class="confidence-dot ${confidenceClass}"></span> ${event.confidence}% Confidence
 `;
 
 // Gallery
 const galleryGrid = document.getElementById('galleryGrid');
 galleryGrid.innerHTML = '';
 galleryImages = event.images || [];
 
 if (event.images && event.images.length > 0) {
 event.images.forEach((img, index) => {
 const item = document.createElement('div');
 item.className = 'gallery-item';
 item.innerHTML = `<img src="${img}" alt="${event.title}" onclick="openLightbox(${index})">`;
 galleryGrid.appendChild(item);
 });
 document.getElementById('modalGallery').style.display = 'block';
 } else {
 document.getElementById('modalGallery').style.display = 'none';
 }
 
 // Location
 if (event.location && event.location.lat) {
 document.getElementById('modalLocation').style.display = 'block';
 document.getElementById('locationAddress').textContent = event.location.address;
 
 // Initialize event map
 setTimeout(() => {
 if (eventMap) {
 eventMap.remove();
 }
 eventMap = L.map('eventMap').setView([event.location.lat, event.location.lng], 13);
 L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
 attribution: '© OpenStreetMap'
 }).addTo(eventMap);
 L.marker([event.location.lat, event.location.lng]).addTo(eventMap);
 }, 100);
 } else {
 document.getElementById('modalLocation').style.display = 'none';
 }
 
 // Context clues
 const contextList = document.getElementById('contextList');
 contextList.innerHTML = '';
 if (event.context && event.context.length > 0) {
 event.context.forEach(clue => {
 const li = document.createElement('li');
 li.textContent = clue;
 contextList.appendChild(li);
 });
 document.getElementById('modalContext').style.display = 'block';
 } else {
 document.getElementById('modalContext').style.display = 'none';
 }
 
 // Show modal
 modal.classList.add('active');
}

// Get Font Awesome icon for event type
function getEventTypeIcon(type) {
 const icons = {
 birth: 'fa-baby',
 school: 'fa-graduation-cap',
 sport: 'fa-running',
 travel: 'fa-plane',
 work: 'fa-briefcase',
 photo: 'fa-camera',
 news: 'fa-newspaper'
 };
 return icons[type] || 'fa-calendar';
}

// Close modal
function closeModal() {
 document.getElementById('eventModal').classList.remove('active');
 if (eventMap) {
 eventMap.remove();
 eventMap = null;
 }
}

// Open lightbox
function openLightbox(index) {
 currentEventIndex = index;
 const lightbox = document.getElementById('lightbox');
 const img = document.getElementById('lightboxImage');
 const caption = document.getElementById('lightboxCaption');
 
 img.src = galleryImages[index];
 caption.textContent = `Image ${index + 1} of ${galleryImages.length}`;
 lightbox.classList.add('active');
}

// Close lightbox
function closeLightbox() {
 document.getElementById('lightbox').classList.remove('active');
}

// Navigate lightbox
function prevImage() {
 currentEventIndex = (currentEventIndex - 1 + galleryImages.length) % galleryImages.length;
 openLightbox(currentEventIndex);
}

function nextImage() {
 currentEventIndex = (currentEventIndex + 1) % galleryImages.length;
 openLightbox(currentEventIndex);
}

// Zoom controls
function zoomIn() {
 if (currentZoom < 3) {
 currentZoom++;
 updateZoomLevel();
 }
}

function zoomOut() {
 if (currentZoom > 0) {
 currentZoom--;
 updateZoomLevel();
 }
}

function updateZoomLevel() {
 const zoomLabels = ['Decade', 'Year', 'Month', 'Day'];
 document.getElementById('zoomLevel').textContent = zoomLabels[currentZoom];
 
 if (timeline) {
 const zoomLevels = [
 1000 * 60 * 60 * 24 * 365 * 10, // Decade
 1000 * 60 * 60 * 24 * 365, // Year
 1000 * 60 * 60 * 24 * 30, // Month
 1000 * 60 * 60 * 24 // Day
 ];
 timeline.setOptions({ zoomMax: zoomLevels[currentZoom] * 5, zoomMin: zoomLevels[currentZoom] / 5 });
 timeline.zoomIn(0.5);
 }
}

function fitTimeline() {
 if (timeline) {
 timeline.fit();
 }
}

// View switching
function switchView(view) {
 currentView = view;
 
 // Update buttons
 document.querySelectorAll('.view-btn').forEach(btn => {
 btn.classList.remove('active');
 });
 document.querySelector(`[data-view="${view}"]`).classList.add('active');
 
 // Update containers
 const timelineContainer = document.getElementById('timelineContainer');
 const mapContainer = document.getElementById('mapContainer');
 const timelineArea = document.querySelector('.timeline-area');
 
 timelineArea.classList.remove('split-view');
 
 switch(view) {
 case 'timeline':
 timelineContainer.style.display = 'block';
 mapContainer.style.display = 'none';
 break;
 case 'map':
 timelineContainer.style.display = 'none';
 mapContainer.style.display = 'block';
 if (map) map.invalidateSize();
 break;
 case 'split':
 timelineContainer.style.display = 'block';
 mapContainer.style.display = 'block';
 timelineArea.classList.add('split-view');
 if (map) setTimeout(() => map.invalidateSize(), 100);
 break;
 }
}

// Filter functions
function applyFilters() {
 const dateFrom = document.getElementById('dateFrom').value;
 const dateTo = document.getElementById('dateTo').value;
 const searchTerm = document.getElementById('searchInput').value.toLowerCase();
 
 // Get checked event types
 const checkedTypes = Array.from(document.querySelectorAll('.checkbox-group input:checked'))
 .map(cb => cb.value);
 
 // Get checked confidence levels
 const checkedConfidence = Array.from(document.querySelectorAll('.confidence-filters input:checked'))
 .map(cb => cb.value);
 
 filteredEvents = allEvents.filter(event => {
 // Date filter
 if (dateFrom && event.start < dateFrom) return false;
 if (dateTo && event.start > dateTo) return false;
 
 // Type filter
 if (!checkedTypes.includes(event.type)) return false;
 
 // Confidence filter
 const confLevel = getConfidenceClass(event.confidence);
 if (!checkedConfidence.includes(confLevel)) return false;
 
 // Search filter
 if (searchTerm) {
 const searchable = `${event.title} ${event.description} ${event.location?.address || ''}`.toLowerCase();
 if (!searchable.includes(searchTerm)) return false;
 }
 
 return true;
 });
 
 // Update timeline
 const timelineData = filteredEvents.map(event => ({
 id: event.id,
 content: event.content,
 start: event.start,
 end: event.end,
 type: event.end ? 'range' : 'point',
 className: event.type,
 title: `${event.title} (${event.confidence}% confidence)`
 }));
 
 timeline.setData(timelineData);
 updateMapMarkers();
 updateStats();
}

function resetFilters() {
 document.getElementById('dateFrom').value = '';
 document.getElementById('dateTo').value = '';
 document.getElementById('searchInput').value = '';
 document.getElementById('dateRange').value = 50;
 
 // Reset checkboxes
 document.querySelectorAll('.checkbox-group input, .confidence-filters input').forEach(cb => {
 cb.checked = true;
 });
 
 filteredEvents = [...allEvents];
 processEvents();
}

function searchEvents() {
 applyFilters();
}

// Update statistics
function updateStats() {
 document.getElementById('totalEvents').textContent = filteredEvents.length;
 
 const photoCount = filteredEvents.filter(e => e.type === 'photo' || (e.images && e.images.length > 0)).length;
 document.getElementById('totalPhotos').textContent = photoCount;
 
 const locations = new Set(filteredEvents.filter(e => e.location).map(e => e.location.address)).size;
 document.getElementById('totalLocations').textContent = locations;
 
 // Calculate coverage (simplified)
 const coverage = Math.min(100, Math.round((filteredEvents.length / 50) * 100));
 document.getElementById('timelineCoverage').textContent = coverage + '%';
}

// Edit event (placeholder)
function editEvent() {
 alert('Edit functionality will be implemented in Phase 2');
}

// Show settings (placeholder)
function showSettings() {
 alert('Settings will be implemented in Phase 2');
}

// Show help (placeholder)
function showHelp() {
 alert('TPTP Timeline Viewer\n\nNavigate: Scroll or drag timeline\nZoom: Use +/- buttons or mouse wheel\nClick events: View details\nFilters: Use sidebar to filter events');
}

// Setup event listeners
function setupEventListeners() {
 // Close modal on outside click
 document.getElementById('eventModal').addEventListener('click', function(e) {
 if (e.target === this) {
 closeModal();
 }
 });
 
 // Close lightbox on outside click
 document.getElementById('lightbox').addEventListener('click', function(e) {
 if (e.target === this) {
 closeLightbox();
 }
 });
 
 // Keyboard navigation
 document.addEventListener('keydown', function(e) {
 if (e.key === 'Escape') {
 closeModal();
 closeLightbox();
 }
 if (document.getElementById('lightbox').classList.contains('active')) {
 if (e.key === 'ArrowLeft') prevImage();
 if (e.key === 'ArrowRight') nextImage();
 }
 });
 
 // Search on Enter
 document.getElementById('searchInput').addEventListener('keypress', function(e) {
 if (e.key === 'Enter') {
 searchEvents();
 }
 });
}
