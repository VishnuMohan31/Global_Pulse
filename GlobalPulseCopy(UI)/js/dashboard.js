// Dashboard Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Check if user is authenticated
    const userToken = localStorage.getItem('userToken');
    const userData = localStorage.getItem('userData');
    
    if (!userToken || !userData) {
        // Redirect to login if not authenticated
        showMessage('Please log in to access the dashboard', 'error');
        setTimeout(() => {
            redirectTo('index.html');
        }, 1500);
        return;
    }
    
    // Load user profile data
    loadUserProfile();
    
    function loadUserProfile() {
        try {
            const user = JSON.parse(userData);
            
            // Update profile information
            const profileName = document.getElementById('profileName');
            const profileEmail = document.getElementById('profileEmail');
            
            if (profileName) {
                profileName.textContent = user.fullName || 'User';
            }
            
            if (profileEmail) {
                profileEmail.textContent = user.email || 'user@example.com';
            }
            
        } catch (error) {
            console.error('Error loading user profile:', error);
            showMessage('Error loading profile data', 'error');
        }
    }
    
    // Add logout functionality
    const logoutLinks = document.querySelectorAll('.nav-link');
    logoutLinks.forEach(link => {
        if (link.textContent.trim().includes('Logout')) {
            link.addEventListener('click', function(e) {
                e.preventDefault();
                
                // Clear user data
                localStorage.removeItem('userToken');
                localStorage.removeItem('userData');
                
                showMessage('Logged out successfully', 'success');
                setTimeout(() => {
                    redirectTo('index.html');
                }, 1000);
            });
        }
    });
    
    // Add click handlers to blog placeholders
    const blogPlaceholders = document.querySelectorAll('.blog-placeholder.clickable');
    blogPlaceholders.forEach(placeholder => {
        placeholder.addEventListener('click', function() {
            const blogId = this.dataset.blogId || 'default';
            window.location.href = `blog-detail.html?id=${blogId}`;
        });
    });

});