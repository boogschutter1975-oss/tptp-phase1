/**
 * TPTP Review Queue JavaScript
 * Handles review queue functionality, batch operations, and approval workflow
 */

// Global variables
let reviewItems = [];
let filteredItems = [];
let selectedItems = new Set();
let currentItem = null;
let currentPage = 0;
const itemsPerPage = 12;

// Sample review data
const sampleReviewItems = [
 {
 id: 1,
 image: 'https://via.placeholder.com/400x300/DDA0DD/FFFFFF?text=Efteling+1990',
 confidence: 92,
 confidenceLevel: 'high',
 date: '1990-08-10',
 formattedDate: 'August 10, 1990',
 location: 'Efteling Theme Park, Kaatsheuvel, Netherlands',
 source: 'tourism',
 sourceName: 'Efteling Archives',
 sourceUrl: 'https://www.efteling.com',
 status: 'pending',
 context: [
 'Facial recognition match: 0.38 distance (excellent)',
 'Date matches your timeline: Efteling visit 1990',
 'Clothing style consistent with early 1990s',
 'Background shows Fairytale Forest attraction'
 ],
 faceDistance: 0.38,
 reasoning: 'Strong facial match combined with known visit to Efteling in 1990'
 },
 {
 id: 2,
 image: 'https://via.placeholder.com/400x300/45B7D1/FFFFFF?text=Football+1988',
 confidence: 78,
 confidenceLevel: 'medium',
 date: '1988-05-15',
 formattedDate: 'May 15, 1988',
 location: 'Sportpark Amsterdam, Netherlands',
 source: 'sports',
 sourceName: 'Sportagraphy',
 sourceUrl: 'https://www.sportagraphy.com',
 status: 'pending',
 context: [
 'Facial recognition match: 0.52 distance (good)',
 'Event matches: Local football competition',
 'Age-appropriate appearance for 1988',
 'Team uniform matches club records'
 ],
 faceDistance: 0.52,
 reasoning: 'Good facial match at youth football event you participated in'
 },
 {
 id: 3,
 image: 'https://via.placeholder.com/400x300/98D8C8/FFFFFF?text=Science+Fair+1995',
 confidence: 85,
 confidenceLevel: 'high',
 date: '1995-03-20',
 formattedDate: 'March 20, 1995',
 location: 'Barlaeus Gymnasium, Amsterdam',
 source: 'news',
 sourceName: 'Amsterdam Weekly',
 sourceUrl: 'https://archives.amsterdamweekly.nl',
 status: 'pending',
 context: [
 'Name mentioned in article text',
 'Photo caption identifies you as winner',
 'School records confirm participation',
 'Date matches competition records'
 ],
 faceDistance: 0.45,
 reasoning: 'Named in news article with photo from science competition'
 },
 {
 id: 4,
 image: 'https://via.placeholder.com/400x300/96CEB4/FFFFFF?text=Marathon+2005',
 confidence: 65,
 confidenceLevel: 'medium',
 date: '2005-04-10',
 formattedDate: 'April 10, 2005',
 location: 'Rotterdam Marathon Route, Netherlands',
 source: 'sports',
 sourceName: 'Marathon Foto',
 sourceUrl: 'https://www.marathonfoto.com',
 status: 'pending',
 context: [
 'Facial recognition match: 0.61 distance (moderate)',
 'Bib number matches your registration',
 'Location on marathon route',
 'Age-appropriate appearance'
 ],
 faceDistance: 0.61,
 reasoning: 'Moderate facial match but bib number confirms identity'
 },
 {
 id: 5,
 image: 'https://via.placeholder.com/400x300/DDA0DD/FFFFFF?text=Disneyland+1992',
 confidence: 45,
 confidenceLevel: 'low',
 date: '1992-07-20',
 formattedDate: 'July 20, 1992',
 location: 'Disneyland Paris, France',
 source: 'tourism',
 sourceName: 'Disney PhotoPass',
 sourceUrl: 'https://www.disneylandparis.com',
 status: 'pending',
 context: [
 'Facial recognition match: 0.72 distance (weak)',
 'Date during known family holiday period',
 'Age-appropriate appearance',
 'Background shows Fantasyland area'
 ],
 faceDistance: 0.72,
 reasoning: 'Weak facial match but during your documented Disneyland trip'
 },
 {
 id: 6,
 image: 'https://via.placeholder.com/400x300/FFEAA7/333333?text=Office+2010',
 confidence: 88,
 confidenceLevel: 'high',
 date: '2010-06-15',
 formattedDate: 'June 15, 2010',
 location: 'TechCorp Rotterdam Office',
 source: 'news',
 sourceName: 'Company Newsletter',
 sourceUrl: 'https://intranet.techcorp.com',
 status: 'pending',
 context: [
 'Named in article about promotion',
 'Photo from company event',
 'Date matches promotion records',
 'Colleagues confirm attendance'
 ],
 faceDistance: 0.41,
 reasoning: 'Named in company newsletter with promotion announcement photo'
 },
 {
 id: 7,
 image: 'https://via.placeholder.com/400x300/96CEB4/FFFFFF?text=Japan+2015',
 confidence: 72,
 confidenceLevel: 'medium',
 date: '2015-08-05',
 formattedDate: 'August 5, 2015',
 location: 'Tokyo, Japan',
 source: 'social',
 sourceName: 'Flickr Public',
 sourceUrl: 'https://www.flickr.com',
 status: 'pending',
 context: [
 'Facial recognition match: 0.55 distance (good)',
 'Geotagged location: Tokyo',
 'Date during your world trip',
 'Background shows Senso-ji Temple'
 ],
 faceDistance: 0.55,
 reasoning: 'Good match during documented Japan visit, geotagged location'
 },
 {
 id: 8,
 image: 'https://via.placeholder.com/400x300/DDA0DD/FFFFFF?text=Thailand+2015',
 confidence: 58,
 confidenceLevel: 'medium',
 date: '2015-09-12',
 formattedDate: 'September 12, 2015',
 location: 'Bangkok, Thailand',
 source: 'social',
 sourceName: 'Instagram Public',
 sourceUrl: 'https://www.instagram.com',
 status: 'pending',
 context: [
 'Facial recognition match: 0.68 distance (moderate)',
 'Location tag: Bangkok',
 'Date during world trip period',
 'Background shows Grand Palace'
 ],
 faceDistance: 0.68,
 reasoning: 'Moderate match during Thailand portion of world trip'
 },
 {
 id: 9,
 image: 'https://via.placeholder.com/400x300/4ECDC4/FFFFFF?text=Graduation+1998',
 confidence: 95,
 confidenceLevel: 'high',
 date: '1998-06-15',
 formattedDate: 'June 15, 1998',
 location: 'Barlaeus Gymnasium, Amsterdam',
 source: 'news',
 sourceName: 'School Archives',
 sourceUrl: 'https://archives.barlaeus.nl',
 status: 'pending',
 context: [
 'Facial recognition match: 0.32 distance (excellent)',
 'Named in graduation program',
 'Date matches graduation records',
 'Classmates identified in photo'
 ],
 faceDistance: 0.32,
 reasoning: 'Excellent facial match at graduation ceremony with full identification'
 },
 {
 id: 10,
 image: 'https://via.placeholder.com/400x300/FF6B6B/FFFFFF?text=Birthday+1985',
 confidence: 82,
 confidenceLevel: 'high',
 date: '1985-03-15',
 formattedDate: 'March 15, 1985',
 location: 'Amsterdam, Netherlands',
 source: 'social',
 sourceName: 'Family Photo Archive',
 sourceUrl: '#',
 status: 'pending',
 context: [
 'Facial recognition match: 0.48 distance (good)',
 'Age-appropriate: 5th birthday',
 'Family members identified',
 'Home setting matches address records'
 ],
 faceDistance: 0.48,
 reasoning: 'Good match for 5th birthday celebration at family home'
 },
 {
 id: 11,
 image: 'https://via.placeholder.com/400x300/45B7D1/FFFFFF?text=Skiing+1994',
 confidence: 38,
 confidenceLevel: 'low',
 date: '1994-02-10',
 formattedDate: 'February 10, 1994',
 location: 'Les Arcs, France',
 source: 'tourism',
 sourceName: 'Ski Resort Photos',
 sourceUrl: 'https://www.lesarcs.com',
 status: 'pending',
 context: [
 'Facial recognition match: 0.78 distance (weak)',
 'Ski pass records show visit',
 'Age-appropriate appearance',
 'Winter clothing obscures features'
 ],
 faceDistance: 0.78,
 reasoning: 'Weak match due to winter clothing, but records show ski trip'
 },
 {
 id: 12,
 image: 'https://via.placeholder.com/400x300/FFEAA7/333333?text=Conference+2012',
 confidence: 91,
 confidenceLevel: 'high',
 date: '2012-11-08',
 formattedDate: 'November 8, 2012',
 location: 'RAI Amsterdam',
 source: 'news',
 sourceName: 'Tech Conference Photos',
 sourceUrl: 'https://www.techconf.nl',
 status: 'pending',
 context: [
 'Facial recognition match: 0.39 distance (excellent)',
 'Speaker badge visible',
 'Conference records confirm attendance',
 'Presentation topic matches your expertise'
 ],
 faceDistance: 0.39,
 reasoning: 'Excellent match as speaker at tech conference'
 }
];

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
 loadReviewItems();
 setupEventListeners();
});

// Load review items
function loadReviewItems() {
 // Try API first
 fetch('/api/review-queue')
 .then(response => {
 if (response.ok) {
 return response.json();
 }
 throw new Error('API not available');
 })
 .then(data => {
 reviewItems = data.items || sampleReviewItems;
 processItems();
 })
 .catch(error => {
 console.log('Using sample data:', error);
 reviewItems = sampleReviewItems;
 processItems();
 });
}

// Process and display items
function processItems() {
 filteredItems = [...reviewItems];
 renderItems();
 updateStats();
}

// Render review items
function renderItems() {
 const grid = document.getElementById('reviewGrid');
 const emptyState = document.getElementById('emptyState');
 const loadMore = document.getElementById('loadMore');
 
 if (filteredItems.length === 0) {
 grid.innerHTML = '';
 emptyState.style.display = 'block';
 loadMore.style.display = 'none';
 return;
 }
 
 emptyState.style.display = 'none';
 
 const startIndex = currentPage * itemsPerPage;
 const endIndex = Math.min(startIndex + itemsPerPage, filteredItems.length);
 const itemsToShow = filteredItems.slice(startIndex, endIndex);
 
 if (currentPage === 0) {
 grid.innerHTML = '';
 }
 
 itemsToShow.forEach(item => {
 const card = createReviewCard(item);
 grid.appendChild(card);
 });
 
 // Show/hide load more button
 loadMore.style.display = endIndex < filteredItems.length ? 'block' : 'none';
}

// Create review card element
function createReviewCard(item) {
 const card = document.createElement('div');
 card.className = `review-card ${item.status}`;
 card.dataset.id = item.id;
 
 const sourceIcon = getSourceIcon(item.source);
 const confidenceClass = item.confidenceLevel;
 
 card.innerHTML = `
 <div class="card-header">
 <label class="card-checkbox">
 <input type="checkbox" onchange="toggleSelection(${item.id})" 
 ${selectedItems.has(item.id) ? 'checked' : ''}>
 </label>
 <img src="${item.image}" alt="Review item" class="card-image" 
 onclick="showDetailModal(${item.id})">
 <div class="card-badges">
 <span class="confidence-badge-card ${confidenceClass}">
 <i class="fas fa-percentage"></i> ${item.confidence}%
 </span>
 <span class="source-badge-card">
 <i class="fas ${sourceIcon}"></i> ${item.sourceName}
 </span>
 </div>
 </div>
 <div class="card-body">
 <div class="card-date">${item.formattedDate}</div>
 <div class="card-location">
 <i class="fas fa-map-marker-alt"></i> ${truncateText(item.location, 40)}
 </div>
 <div class="card-context">
 <strong>Why:</strong> ${truncateText(item.reasoning, 60)}
 </div>
 ${getCardActions(item)}
 </div>
 `;
 
 return card;
}

// Get card actions based on status
function getCardActions(item) {
 if (item.status === 'pending') {
 return `
 <div class="card-actions">
 <button class="card-btn yes" onclick="quickReview(${item.id}, 'approve')">
 <i class="fas fa-check"></i> Yes
 </button>
 <button class="card-btn no" onclick="quickReview(${item.id}, 'reject')">
 <i class="fas fa-times"></i> No
 </button>
 <button class="card-btn unsure" onclick="quickReview(${item.id}, 'unsure')">
 <i class="fas fa-question"></i>
 </button>
 </div>
 `;
 } else {
 const statusText = {
 approved: 'Approved',
 rejected: 'Rejected',
 unsure: 'Unsure'
 };
 const statusClass = item.status;
 return `
 <div class="card-status ${statusClass}">
 <i class="fas fa-${item.status === 'approved' ? 'check' : item.status === 'rejected' ? 'times' : 'question'}"></i>
 ${statusText[item.status]}
 </div>
 `;
 }
}

// Get source icon
function getSourceIcon(source) {
 const icons = {
 news: 'fa-newspaper',
 tourism: 'fa-camera',
 sports: 'fa-running',
 social: 'fa-share-alt'
 };
 return icons[source] || 'fa-database';
}

// Truncate text
function truncateText(text, maxLength) {
 if (text.length <= maxLength) return text;
 return text.substring(0, maxLength) + '...';
}

// Toggle item selection
function toggleSelection(id) {
 if (selectedItems.has(id)) {
 selectedItems.delete(id);
 } else {
 selectedItems.add(id);
 }
 
 updateBatchButtons();
 updateCardSelection(id);
}

// Update card selection visual
function updateCardSelection(id) {
 const card = document.querySelector(`.review-card[data-id="${id}"]`);
 if (card) {
 if (selectedItems.has(id)) {
 card.classList.add('selected');
 } else {
 card.classList.remove('selected');
 }
 }
}

// Toggle select all
function toggleSelectAll() {
 const selectAllCheckbox = document.getElementById('selectAll');
 
 if (selectAllCheckbox.checked) {
 filteredItems.forEach(item => {
 if (item.status === 'pending') {
 selectedItems.add(item.id);
 }
 });
 } else {
 selectedItems.clear();
 }
 
 // Re-render to update checkboxes
 renderItems();
 updateBatchButtons();
}

// Update batch action buttons
function updateBatchButtons() {
 const count = selectedItems.size;
 document.getElementById('selectedCount').textContent = `${count} selected`;
 
 const hasSelection = count > 0;
 document.getElementById('batchApproveBtn').disabled = !hasSelection;
 document.getElementById('batchRejectBtn').disabled = !hasSelection;
 document.getElementById('batchUnsureBtn').disabled = !hasSelection;
}

// Quick review from card
function quickReview(id, action) {
 const item = reviewItems.find(i => i.id === id);
 if (item) {
 item.status = action;
 updateItemStatus(id, action);
 updateStats();
 showToast(`Item ${action === 'approve' ? 'approved' : action === 'reject' ? 'rejected' : 'marked as unsure'}`, 'success');
 }
}

// Update item status
function updateItemStatus(id, status) {
 const item = reviewItems.find(i => i.id === id);
 if (item) {
 item.status = status;
 }
 
 // Re-render if filtered by status
 const statusFilter = document.getElementById('statusFilter').value;
 if (statusFilter !== 'all' && statusFilter !== status) {
 filterQueue();
 } else {
 // Update card in place
 const card = document.querySelector(`.review-card[data-id="${id}"]`);
 if (card) {
 card.className = `review-card ${status}`;
 const cardBody = card.querySelector('.card-body');
 const item = reviewItems.find(i => i.id === id);
 if (item) {
 // Replace actions with status
 const actionsDiv = cardBody.querySelector('.card-actions');
 if (actionsDiv) {
 actionsDiv.outerHTML = getCardActions(item);
 }
 }
 }
 }
}

// Batch operations
function batchApprove() {
 batchAction('approve', 'approved');
}

function batchReject() {
 batchAction('reject', 'rejected');
}

function batchUnsure() {
 batchAction('unsure', 'unsure');
}

function batchAction(action, status) {
 const ids = Array.from(selectedItems);
 ids.forEach(id => {
 updateItemStatus(id, status);
 });
 
 selectedItems.clear();
 document.getElementById('selectAll').checked = false;
 updateBatchButtons();
 filterQueue();
 updateStats();
 
 showToast(`${ids.length} items ${action === 'approve' ? 'approved' : action === 'reject' ? 'rejected' : 'marked as unsure'}`, 'success');
}

// Filter queue
function filterQueue() {
 const confidenceFilter = document.getElementById('confidenceFilter').value;
 const statusFilter = document.getElementById('statusFilter').value;
 const sourceFilter = document.getElementById('sourceFilter').value;
 const searchTerm = document.getElementById('queueSearch').value.toLowerCase();
 
 filteredItems = reviewItems.filter(item => {
 // Confidence filter
 if (confidenceFilter !== 'all' && item.confidenceLevel !== confidenceFilter) {
 return false;
 }
 
 // Status filter
 if (statusFilter !== 'all' && item.status !== statusFilter) {
 return false;
 }
 
 // Source filter
 if (sourceFilter !== 'all' && item.source !== sourceFilter) {
 return false;
 }
 
 // Search filter
 if (searchTerm) {
 const searchable = `${item.formattedDate} ${item.location} ${item.reasoning} ${item.sourceName}`.toLowerCase();
 if (!searchable.includes(searchTerm)) {
 return false;
 }
 }
 
 return true;
 });
 
 currentPage = 0;
 selectedItems.clear();
 document.getElementById('selectAll').checked = false;
 updateBatchButtons();
 renderItems();
}

// Load more items
function loadMoreItems() {
 currentPage++;
 renderItems();
}

// Show detail modal
function showDetailModal(id) {
 currentItem = reviewItems.find(i => i.id === id);
 if (!currentItem) return;
 
 const modal = document.getElementById('detailModal');
 
 // Set content
 document.getElementById('detailImage').src = currentItem.image;
 
 // Confidence badge
 const confidenceBadge = document.getElementById('detailConfidence');
 confidenceBadge.className = `confidence-badge-large ${currentItem.confidenceLevel === 'high' ? 'high' : currentItem.confidenceLevel === 'medium' ? 'medium' : 'low'}`;
 confidenceBadge.innerHTML = `
 <span class="confidence-dot ${currentItem.confidenceLevel}"></span>
 <span class="confidence-text">${currentItem.confidence}% Match</span>
 `;
 
 // Source badge
 const sourceIcon = getSourceIcon(currentItem.source);
 document.getElementById('detailSource').innerHTML = `
 <i class="fas ${sourceIcon}"></i> ${currentItem.sourceName}
 `;
 
 // Date
 document.getElementById('detailDate').textContent = currentItem.formattedDate;
 document.getElementById('dateReason').textContent = currentItem.reasoning;
 
 // Location
 document.getElementById('detailLocation').textContent = currentItem.location;
 
 // Context clues
 const contextList = document.getElementById('detailContext');
 contextList.innerHTML = currentItem.context.map(clue => `<li>${clue}</li>`).join('');
 
 // Source link
 document.getElementById('detailSourceLink').href = currentItem.sourceUrl;
 
 // Show modal
 modal.classList.add('active');
}

// Close detail modal
function closeDetailModal() {
 document.getElementById('detailModal').classList.remove('active');
 currentItem = null;
}

// Review item from modal
function reviewItem(action) {
 if (!currentItem) return;
 
 quickReview(currentItem.id, action);
 closeDetailModal();
}

// Open full image
function openFullImage() {
 if (!currentItem) return;
 
 const lightbox = document.getElementById('imageLightbox');
 document.getElementById('lightboxFullImage').src = currentItem.image;
 document.getElementById('lightboxInfo').innerHTML = `
 <strong>${currentItem.formattedDate}</strong> - ${currentItem.location}<br>
 Source: ${currentItem.sourceName} | Confidence: ${currentItem.confidence}%
 `;
 lightbox.classList.add('active');
}

// Close image lightbox
function closeImageLightbox() {
 document.getElementById('imageLightbox').classList.remove('active');
}

// Download image
function downloadImage() {
 if (!currentItem) return;
 
 const link = document.createElement('a');
 link.href = currentItem.image;
 link.download = `tptp-review-${currentItem.id}.jpg`;
 link.click();
 
 showToast('Image download started', 'info');
}

// Update statistics
function updateStats() {
 const pending = reviewItems.filter(i => i.status === 'pending').length;
 const approved = reviewItems.filter(i => i.status === 'approved').length;
 const rejected = reviewItems.filter(i => i.status === 'rejected').length;
 const unsure = reviewItems.filter(i => i.status === 'unsure').length;
 const reviewed = approved + rejected + unsure;
 
 document.getElementById('pendingCount').textContent = pending;
 document.getElementById('reviewedCount').textContent = reviewed;
 document.getElementById('approvedCount').textContent = approved;
 document.getElementById('rejectedCount').textContent = rejected;
}

// Show toast notification
function showToast(message, type = 'info') {
 const container = document.getElementById('toastContainer');
 const toast = document.createElement('div');
 toast.className = `toast ${type}`;
 
 const icon = type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-circle' : 'info-circle';
 toast.innerHTML = `<i class="fas fa-${icon}"></i> ${message}`;
 
 container.appendChild(toast);
 
 setTimeout(() => {
 toast.remove();
 }, 3000);
}

// Setup event listeners
function setupEventListeners() {
 // Close modal on outside click
 document.getElementById('detailModal').addEventListener('click', function(e) {
 if (e.target === this) {
 closeDetailModal();
 }
 });
 
 // Close lightbox on outside click
 document.getElementById('imageLightbox').addEventListener('click', function(e) {
 if (e.target === this) {
 closeImageLightbox();
 }
 });
 
 // Keyboard navigation
 document.addEventListener('keydown', function(e) {
 if (e.key === 'Escape') {
 closeDetailModal();
 closeImageLightbox();
 }
 });
}

// Settings placeholder
function showSettings() {
 alert('Settings will be implemented in Phase 2');
}

// Help placeholder
function showHelp() {
 alert('TPTP Review Queue\n\n1. Review each discovered item\n2. Click Yes to add to timeline\n3. Click No to reject\n4. Click Unsure to review later\n5. Use batch actions for multiple items\n6. Filter by confidence, status, or source');
}
