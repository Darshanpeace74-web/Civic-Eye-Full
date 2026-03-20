/**
 * Civic Eye - Authentication JavaScript
 * ======================================
 * Handles authentication state and redirects.
 */

// Automatically redirect if already logged in
(function checkAuthState() {
    const token = localStorage.getItem('token');
    const userType = localStorage.getItem('userType');

    // Get current page
    const currentPage = window.location.pathname;

    // If on login/register page and already authenticated, redirect to dashboard
    if (token && (currentPage.includes('login') || currentPage.includes('register'))) {
        if (userType === 'admin' && currentPage.includes('admin')) {
            window.location.href = 'dashboard.html';
        } else if (userType === 'citizen' && currentPage.includes('citizen')) {
            window.location.href = 'dashboard.html';
        }
    }
})();
