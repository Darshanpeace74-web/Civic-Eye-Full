/**
 * Civic Eye - Utility Functions
 * ==============================
 * Common utility functions used across the application.
 */

// API Base URL - Change this for production
const API_BASE_URL = 'http://localhost:5000';

/**
 * Get authentication token from localStorage
 */
function getToken() {
    return localStorage.getItem('token');
}

/**
 * Get current user from localStorage
 */
function getCurrentUser() {
    const user = localStorage.getItem('user');
    return user ? JSON.parse(user) : null;
}

/**
 * Get user type (citizen or admin)
 */
function getUserType() {
    return localStorage.getItem('userType');
}

/**
 * Check if user is authenticated
 */
function isAuthenticated() {
    return !!getToken();
}

/**
 * Logout user and redirect to appropriate login page
 */
function logout() {
    const userType = localStorage.getItem('userType');
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    localStorage.removeItem('userType');

    // Redirect to appropriate login page based on user type
    if (userType === 'admin') {
        window.location.href = '../admin/login.html';
    } else {
        window.location.href = '../citizen/login.html';
    }
}

/**
 * Make authenticated API request
 * NOTE: For hackathon demo - NO auto-logout on errors
 */
async function apiRequest(endpoint, options = {}) {
    const token = getToken();

    const headers = {
        ...options.headers
    };

    // Add auth token if available
    if (token) {
        headers['Authorization'] = `Bearer ${token}`;
    }

    // Add JSON content type if not FormData
    if (!(options.body instanceof FormData)) {
        headers['Content-Type'] = 'application/json';
    }

    try {
        const response = await fetch(API_BASE_URL + endpoint, {
            ...options,
            headers
        });

        const data = await response.json();

        // HACKATHON: NEVER auto-logout - just return the response
        // Let the calling code handle any errors
        // This prevents redirect loops caused by API failures

        return { response, data };
    } catch (error) {
        console.error('API Error:', error);
        // HACKATHON: Don't throw, just return error object
        return { response: null, data: { error: error.message }, networkError: true };
    }
}

/**
 * Format date for display
 */
function formatDate(dateString) {
    if (!dateString) return '-';

    const date = new Date(dateString);
    return date.toLocaleDateString('en-IN', {
        day: '2-digit',
        month: 'short',
        year: 'numeric',
        hour: '2-digit',
        minute: '2-digit'
    });
}

/**
 * Format date as relative time (e.g., "2 hours ago")
 */
function formatRelativeTime(dateString) {
    if (!dateString) return '-';

    const date = new Date(dateString);
    const now = new Date();
    const diff = now - date;

    const seconds = Math.floor(diff / 1000);
    const minutes = Math.floor(seconds / 60);
    const hours = Math.floor(minutes / 60);
    const days = Math.floor(hours / 24);

    if (days > 0) return `${days} day${days > 1 ? 's' : ''} ago`;
    if (hours > 0) return `${hours} hour${hours > 1 ? 's' : ''} ago`;
    if (minutes > 0) return `${minutes} minute${minutes > 1 ? 's' : ''} ago`;
    return 'Just now';
}

/**
 * Get status badge class
 */
function getStatusBadgeClass(status) {
    const statusClasses = {
        'Submitted': 'badge-submitted',
        'Reviewed': 'badge-reviewed',
        'In Progress': 'badge-in-progress',
        'Assigned': 'badge-assigned',
        'Work Completed': 'badge-completed',
        'Verified': 'badge-verified',
        'Resolved': 'badge-resolved',
        'Rework Required': 'badge-danger'
    };
    return statusClasses[status] || 'badge-submitted';
}

/**
 * Get priority badge class
 */
function getPriorityBadgeClass(priority) {
    const priorityClasses = {
        'HIGH': 'badge-high',
        'MEDIUM': 'badge-medium',
        'LOW': 'badge-low'
    };
    return priorityClasses[priority] || 'badge-medium';
}

/**
 * Get user's current GPS location
 */
function getCurrentLocation() {
    return new Promise((resolve, reject) => {
        if (!navigator.geolocation) {
            reject(new Error('Geolocation is not supported by your browser'));
            return;
        }

        navigator.geolocation.getCurrentPosition(
            (position) => {
                resolve({
                    latitude: position.coords.latitude,
                    longitude: position.coords.longitude,
                    accuracy: position.coords.accuracy
                });
            },
            (error) => {
                let message = 'Unable to get location';
                switch (error.code) {
                    case error.PERMISSION_DENIED:
                        message = 'Location permission denied';
                        break;
                    case error.POSITION_UNAVAILABLE:
                        message = 'Location information unavailable';
                        break;
                    case error.TIMEOUT:
                        message = 'Location request timed out';
                        break;
                }
                reject(new Error(message));
            },
            {
                enableHighAccuracy: true,
                timeout: 10000,
                maximumAge: 0
            }
        );
    });
}

/**
 * Debounce function to limit API calls
 */
function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

/**
 * Truncate text to specified length
 */
function truncateText(text, maxLength = 100) {
    if (!text) return '';
    return text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
}

/**
 * Category icons mapping
 */
const CATEGORY_ICONS = {
    'Electricity': 'fas fa-bolt',
    'Drainage': 'fas fa-water',
    'Road': 'fas fa-road',
    'Roads & Traffic': 'fas fa-road',
    'Garbage': 'fas fa-trash',
    'Garbage & Sanitation': 'fas fa-trash',
    'Water': 'fas fa-tint',
    'Water & Drainage': 'fas fa-tint',
    'Streetlight': 'fas fa-lightbulb',
    'Streetlights': 'fas fa-lightbulb',
    'Public Safety': 'fas fa-shield-alt',
    'Parks & Gardens': 'fas fa-tree',
    'Noise Pollution': 'fas fa-volume-up',
    'Other': 'fas fa-question-circle'
};

/**
 * Get category icon class
 */
function getCategoryIcon(category) {
    return CATEGORY_ICONS[category] || CATEGORY_ICONS['Other'];
}

/**
 * Show toast notification
 */
function showToast(message, type = 'info') {
    // Create toast container if not exists
    let container = document.getElementById('toast-container');
    if (!container) {
        container = document.createElement('div');
        container.id = 'toast-container';
        container.style.cssText = `
            position: fixed;
            bottom: 20px;
            right: 20px;
            z-index: 9999;
            display: flex;
            flex-direction: column;
            gap: 10px;
        `;
        document.body.appendChild(container);
    }

    // Create toast
    const toast = document.createElement('div');
    toast.className = `alert alert-${type}`;
    toast.style.cssText = `
        min-width: 300px;
        animation: slideIn 0.3s ease;
    `;
    toast.innerHTML = `
        <i class="fas fa-${type === 'success' ? 'check-circle' : type === 'danger' ? 'exclamation-circle' : 'info-circle'} alert-icon"></i>
        <span>${message}</span>
    `;

    container.appendChild(toast);

    // Auto remove after 4 seconds
    setTimeout(() => {
        toast.style.animation = 'slideOut 0.3s ease';
        setTimeout(() => toast.remove(), 300);
    }, 4000);
}

/**
 * Validate email format
 */
function isValidEmail(email) {
    const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
    return re.test(email);
}

/**
 * File size formatter
 */
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
}
