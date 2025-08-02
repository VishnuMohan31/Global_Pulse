// Dashboard Page JavaScript - Authentication & User Management

document.addEventListener('DOMContentLoaded', function () {
    console.log('Dashboard script loaded');

    // Check authentication on page load
    checkAuthentication();

    // Load user profile information
    loadUserProfile();

    // Setup logout functionality - SIMPLE APPROACH
    setupLogoutSimple();

    // Navigation handlers are now in HTML onclick attributes
    console.log('✅ Navigation handlers ready (using direct HTML onclick)');
});

/**
 * Check if user is authenticated and redirect if not
 */
function checkAuthentication() {
    const token = localStorage.getItem('userToken');
    const userData = localStorage.getItem('userData');

    if (!token || !userData) {
        showMessage('Please login to access the dashboard', 'error');
        setTimeout(() => {
            window.location.href = 'index.html';
        }, 1500);
        return false;
    }

    // Verify token with Flask API
    fetch('http://localhost:5000/api/verify-token', {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        }
    })
        .then(response => response.json())
        .then(data => {
            if (!data.valid) {
                // Token is invalid, clear storage and redirect
                localStorage.removeItem('userToken');
                localStorage.removeItem('userData');
                showMessage('Session expired. Please log in again.', 'error');
                setTimeout(() => {
                    window.location.href = 'index.html';
                }, 1500);
            }
        })
        .catch(error => {
            console.error('Token verification error:', error);
            // On network error, allow access but show warning
            showMessage('Unable to verify session. Some features may be limited.', 'warning');
        });

    return true;
}

/**
 * Load and display user profile information
 */
function loadUserProfile() {
    const userData = localStorage.getItem('userData');

    if (!userData) {
        return;
    }

    try {
        const user = JSON.parse(userData);

        // Update profile information in the UI
        const profileName = document.getElementById('profileName');
        const profileEmail = document.getElementById('profileEmail');

        if (profileName) {
            profileName.textContent = user.username || 'User';
        }

        if (profileEmail) {
            profileEmail.textContent = user.email || 'No email';
        }

        // Update welcome message in header
        const headerTitle = document.querySelector('.dashboard-header h1');
        if (headerTitle) {
            headerTitle.textContent = `Welcome back, ${user.username || 'User'}!`;
        }

    } catch (error) {
        console.error('Error parsing user data:', error);
        showMessage('Error loading profile information', 'error');
    }
}

/**
 * Setup logout functionality - SIMPLE APPROACH
 */
function setupLogoutSimple() {
    console.log('🔧 Setting up logout - simple approach');

    // Wait a bit for DOM to be fully ready
    setTimeout(() => {
        // Method 1: Direct query for logout elements
        const logoutSpans = document.querySelectorAll('span');
        console.log('Found spans:', logoutSpans.length);

        logoutSpans.forEach((span, index) => {
            if (span.textContent.trim() === 'Logout') {
                console.log('Found logout span at index:', index);
                const logoutLink = span.closest('a');
                if (logoutLink) {
                    console.log('Found logout link parent');

                    // Add click event
                    logoutLink.onclick = function (e) {
                        e.preventDefault();
                        console.log('🚪 LOGOUT CLICKED!');
                        handleLogoutSimple();
                        return false;
                    };

                    console.log('✅ Logout onclick handler attached');
                }
            }
        });

        // Method 2: Backup - find by icon
        const logoutIcons = document.querySelectorAll('.fa-sign-out-alt');
        console.log('Found logout icons:', logoutIcons.length);

        logoutIcons.forEach((icon, index) => {
            console.log('Found logout icon at index:', index);
            const logoutLink = icon.closest('a');
            if (logoutLink) {
                logoutLink.onclick = function (e) {
                    e.preventDefault();
                    console.log('🚪 LOGOUT CLICKED (via icon)!');
                    handleLogoutSimple();
                    return false;
                };
                console.log('✅ Backup logout handler attached');
            }
        });

    }, 500); // Wait 500ms for DOM
}

/**
 * Handle user logout - CLEAN VERSION (NO ALERTS)
 */
function handleLogoutSimple() {
    const token = localStorage.getItem('userToken');

    if (!token) {
        redirectToLogin();
        return;
    }

    // Call Flask API logout endpoint (silent)
    fetch('http://localhost:5000/api/logout', {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        }
    }).catch(() => {
        // Ignore API errors
    }).finally(() => {
        // Always clear local storage and redirect
        localStorage.removeItem('userToken');
        localStorage.removeItem('userData');
        window.location.href = 'index.html';
    });
}

/**
 * Handle user logout - BACKUP VERSION (NO ALERTS)
 */
function handleLogout() {
    handleLogoutSimple();
}

/**
 * Redirect to login page and clear storage
 */
function redirectToLogin() {
    localStorage.removeItem('userToken');
    localStorage.removeItem('userData');
    window.location.href = 'index.html';
}

/**
 * Setup navigation handlers - Connected to Flask API endpoints
 */
function setupNavigation() {
    console.log('🔧 Setting up navigation handlers...');

    const navLinks = document.querySelectorAll('.nav-link');
    console.log('Found navigation links:', navLinks.length);

    navLinks.forEach((link, index) => {
        const spanElement = link.querySelector('span');
        if (!spanElement) {
            console.log(`Link ${index}: No span element found`);
            return;
        }

        const linkText = spanElement.textContent.trim();
        console.log(`Link ${index}: "${linkText}"`);

        // Skip logout link as it's handled separately
        if (linkText === 'Logout') {
            console.log('Skipping logout link (handled separately)');
            return;
        }

        // Remove any existing event listeners by cloning the element
        const newLink = link.cloneNode(true);
        link.parentNode.replaceChild(newLink, link);

        newLink.addEventListener('click', function (e) {
            e.preventDefault();
            console.log(`🔥 Navigation clicked: "${linkText}"`);

            // Handle different navigation items with API integration
            switch (linkText) {
                case 'Dashboard':
                    console.log('Loading dashboard content...');
                    loadDashboardContent();
                    break;

                case 'Edit Profile':
                    console.log('Opening edit profile modal...');
                    openEditProfileModal();
                    break;

                case 'Settings':
                    console.log('Opening settings modal...');
                    openSettingsModal();
                    break;

                case 'Notifications':
                    console.log('Opening notifications modal...');
                    openNotificationsModal();
                    break;

                case 'Saved Posts':
                    console.log('Opening saved posts modal...');
                    openSavedPostsModal();
                    break;

                default:
                    console.log('Unknown navigation item:', linkText);
                    break;
            }
        });

        console.log(`✅ Event listener attached to: "${linkText}"`);
    });

    console.log('✅ Navigation setup complete');
}

/**
 * Utility function to show messages (uses main.js function)
 */
function showMessage(message, type = 'info') {
    // Check if main.js showMessage is available globally
    if (typeof window.showMessage === 'function' && window.showMessage !== showMessage) {
        window.showMessage(message, type);
    } else {
        // Fallback: create our own message display
        console.log(`${type.toUpperCase()}: ${message}`);

        // Create simple message display
        const messageDiv = document.createElement('div');
        messageDiv.textContent = message;
        messageDiv.style.cssText = `
            position: fixed;
            top: 20px;
            right: 20px;
            padding: 15px 20px;
            border-radius: 8px;
            color: white;
            font-weight: bold;
            z-index: 1000;
            background: ${type === 'success' ? '#28a745' : type === 'error' ? '#dc3545' : '#17a2b8'};
        `;

        document.body.appendChild(messageDiv);

        // Remove after 3 seconds
        setTimeout(() => {
            if (messageDiv.parentNode) {
                messageDiv.parentNode.removeChild(messageDiv);
            }
        }, 3000);
    }
}

/**
 * Get user token for API calls
 */
function getUserToken() {
    return localStorage.getItem('userToken');
}

/**
 * Get user data
 */
function getUserData() {
    const userData = localStorage.getItem('userData');
    return userData ? JSON.parse(userData) : null;
}

/**
 * Check if user is logged in
 */
function isLoggedIn() {
    return !!(localStorage.getItem('userToken') && localStorage.getItem('userData'));
}

/**
 * Load dashboard content (refresh)
 */
function loadDashboardContent() {
    showMessage('Dashboard refreshed', 'success');
    loadUserProfile();
}

/**
 * Open Edit Profile Modal - Connected to PUT /api/user/update
 */
function openEditProfileModal() {
    console.log('🔥 openEditProfileModal called');

    const token = getUserToken();
    console.log('Token exists:', !!token);

    if (!token) {
        showMessage('No authentication token found', 'error');
        return;
    }

    console.log('Fetching user profile...');
    showMessage('Loading profile...', 'info');

    // Get current user profile first
    fetch('http://localhost:5000/api/user/profile', {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        }
    })
        .then(response => {
            console.log('Profile API response status:', response.status);
            return response.json();
        })
        .then(data => {
            console.log('Profile API response:', data);
            if (data.user) {
                console.log('Showing edit profile modal...');
                showEditProfileModal(data.user);
            } else {
                console.error('No user data in response');
                showMessage('Failed to load profile data', 'error');
            }
        })
        .catch(error => {
            console.error('Profile fetch error:', error);
            showMessage('Error loading profile: ' + error.message, 'error');
        });
}

/**
 * Open Settings Modal - Connected to GET/PUT /api/user/preferences
 */
function openSettingsModal() {
    console.log('🔥 openSettingsModal called');

    const token = getUserToken();
    console.log('Token exists:', !!token);

    if (!token) {
        showMessage('No authentication token found', 'error');
        return;
    }

    console.log('Fetching user preferences...');
    showMessage('Loading preferences...', 'info');

    // Get user preferences
    fetch('http://localhost:5000/api/user/preferences', {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        }
    })
        .then(response => {
            console.log('Preferences API response status:', response.status);
            return response.json();
        })
        .then(data => {
            console.log('Preferences API response:', data);
            if (data.preferences) {
                console.log('Showing settings modal...');
                showSettingsModal(data.preferences);
            } else {
                console.error('No preferences data in response');
                showMessage('Failed to load preferences', 'error');
            }
        })
        .catch(error => {
            console.error('Preferences fetch error:', error);
            showMessage('Error loading preferences: ' + error.message, 'error');
        });
}

/**
 * Open Notifications Modal - Connected to GET /api/user/sessions
 */
function openNotificationsModal() {
    console.log('🔥 openNotificationsModal called');

    const token = getUserToken();
    console.log('Token exists:', !!token);

    if (!token) {
        showMessage('No authentication token found', 'error');
        return;
    }

    console.log('Fetching user sessions...');
    showMessage('Loading sessions...', 'info');

    // Get user sessions (for notifications)
    fetch('http://localhost:5000/api/user/sessions', {
        method: 'GET',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        }
    })
        .then(response => {
            console.log('Sessions API response status:', response.status);
            return response.json();
        })
        .then(data => {
            console.log('Sessions API response:', data);
            showNotificationsModal(data);
        })
        .catch(error => {
            console.error('Sessions fetch error:', error);
            showMessage('Error loading notifications: ' + error.message, 'error');
        });
}

/**
 * Open Saved Posts Modal - Future feature
 */
function openSavedPostsModal() {
    showMessage('Saved Posts feature will be available soon!', 'info');
}

/**
 * Show Edit Profile Modal
 */
function showEditProfileModal(user) {
    const modalHTML = `
        <div id="editProfileModal" class="modal-overlay">
            <div class="modal-content">
                <div class="modal-header">
                    <h3>Edit Profile</h3>
                    <button class="modal-close" onclick="closeModal('editProfileModal')">&times;</button>
                </div>
                <div class="modal-body">
                    <form id="editProfileForm">
                        <div class="form-group">
                            <label for="editUsername">Username</label>
                            <input type="text" id="editUsername" value="${user.username}" readonly>
                            <small>Username cannot be changed</small>
                        </div>
                        <div class="form-group">
                            <label for="editEmail">Email</label>
                            <input type="email" id="editEmail" value="${user.email}" required>
                        </div>
                        <div class="form-group">
                            <label for="editPassword">New Password (optional)</label>
                            <input type="password" id="editPassword" placeholder="Leave blank to keep current password">
                        </div>
                        <div class="form-actions">
                            <button type="button" onclick="closeModal('editProfileModal')" class="btn-secondary">Cancel</button>
                            <button type="submit" class="btn-primary">Update Profile</button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    `;

    document.body.insertAdjacentHTML('beforeend', modalHTML);

    // Handle form submission
    document.getElementById('editProfileForm').addEventListener('submit', function (e) {
        e.preventDefault();
        updateUserProfile();
    });
}

/**
 * Show Settings Modal
 */
function showSettingsModal(preferences) {
    const modalHTML = `
        <div id="settingsModal" class="modal-overlay">
            <div class="modal-content settings-modal">
                <div class="modal-header">
                    <h3><i class="fas fa-cog"></i> News Preferences</h3>
                    <button class="modal-close" onclick="closeModal('settingsModal')">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="preferences-intro">
                        <p>Personalize your Global Pulse experience by setting your news preferences.</p>
                    </div>
                    
                    <form id="settingsForm">
                        <!-- Language Preferences -->
                        <div class="preference-section">
                            <h4><i class="fas fa-globe"></i> Language Preferences</h4>
                            <div class="form-group">
                                <label for="settingsLanguage">Preferred Language for News</label>
                                <select id="settingsLanguage" class="form-select">
                                    <option value="en" ${preferences.language === 'en' ? 'selected' : ''}>🇺🇸 English</option>
                                    <option value="es" ${preferences.language === 'es' ? 'selected' : ''}>🇪🇸 Spanish (Español)</option>
                                    <option value="fr" ${preferences.language === 'fr' ? 'selected' : ''}>🇫🇷 French (Français)</option>
                                    <option value="de" ${preferences.language === 'de' ? 'selected' : ''}>🇩🇪 German (Deutsch)</option>
                                    <option value="it" ${preferences.language === 'it' ? 'selected' : ''}>🇮🇹 Italian (Italiano)</option>
                                    <option value="pt" ${preferences.language === 'pt' ? 'selected' : ''}>🇵🇹 Portuguese (Português)</option>
                                    <option value="ru" ${preferences.language === 'ru' ? 'selected' : ''}>🇷🇺 Russian (Русский)</option>
                                    <option value="zh" ${preferences.language === 'zh' ? 'selected' : ''}>🇨🇳 Chinese (中文)</option>
                                    <option value="ja" ${preferences.language === 'ja' ? 'selected' : ''}>🇯🇵 Japanese (日本語)</option>
                                    <option value="ar" ${preferences.language === 'ar' ? 'selected' : ''}>🇸🇦 Arabic (العربية)</option>
                                </select>
                                <small>Choose your preferred language for news content</small>
                            </div>
                        </div>

                        <!-- News Categories -->
                        <div class="preference-section">
                            <h4><i class="fas fa-tags"></i> News Categories</h4>
                            <p class="section-description">Select the types of news you're interested in:</p>
                            <div class="category-grid">
                                ${generateEnhancedCategoryCheckboxes(preferences.categories)}
                            </div>
                        </div>

                        <!-- News Sources -->
                        <div class="preference-section">
                            <h4><i class="fas fa-newspaper"></i> Preferred News Sources</h4>
                            <div class="form-group">
                                <label for="settingsSources">Your Trusted News Sources</label>
                                <div class="sources-input-container">
                                    <textarea id="settingsSources" 
                                              placeholder="Enter your preferred news sources separated by commas&#10;Example: BBC, CNN, Reuters, The Guardian, Associated Press"
                                              rows="3">${preferences.sources.join(', ')}</textarea>
                                </div>
                                <small>Add your favorite news sources to get personalized content</small>
                            </div>
                            
                            <!-- Popular Sources Quick Add -->
                            <div class="popular-sources">
                                <label>Quick Add Popular Sources:</label>
                                <div class="source-tags">
                                    ${generatePopularSourceTags()}
                                </div>
                            </div>
                        </div>

                        <div class="form-actions">
                            <button type="button" onclick="closeModal('settingsModal')" class="btn-secondary">
                                <i class="fas fa-times"></i> Cancel
                            </button>
                            <button type="submit" class="btn-primary">
                                <i class="fas fa-save"></i> Save Preferences
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    `;

    document.body.insertAdjacentHTML('beforeend', modalHTML);

    // Handle form submission
    document.getElementById('settingsForm').addEventListener('submit', function (e) {
        e.preventDefault();
        updateUserPreferences();
    });
}

/**
 * Show Notifications Modal
 */
function showNotificationsModal(sessionData) {
    const sessions = sessionData.active_sessions || [];
    const sessionsHTML = sessions.length > 0
        ? sessions.map(session => `
            <div class="session-item">
                <div class="session-info">
                    <strong>IP:</strong> ${session.ip_address}<br>
                    <strong>Device:</strong> ${session.user_agent.substring(0, 50)}...<br>
                    <strong>Last Active:</strong> ${new Date(session.last_seen).toLocaleString()}
                </div>
            </div>
        `).join('')
        : '<p>No active sessions found.</p>';

    const modalHTML = `
        <div id="notificationsModal" class="modal-overlay">
            <div class="modal-content">
                <div class="modal-header">
                    <h3>Active Sessions</h3>
                    <button class="modal-close" onclick="closeModal('notificationsModal')">&times;</button>
                </div>
                <div class="modal-body">
                    <div class="sessions-list">
                        <h4>Your Active Sessions (${sessions.length})</h4>
                        ${sessionsHTML}
                    </div>
                    <div class="security-actions">
                        <button onclick="revokeAllTokens()" class="btn-danger">Revoke All Sessions</button>
                    </div>
                </div>
            </div>
        </div>
    `;

    document.body.insertAdjacentHTML('beforeend', modalHTML);
}

/**
 * Generate enhanced category checkboxes with icons and descriptions
 */
function generateEnhancedCategoryCheckboxes(selectedCategories) {
    const categoryData = [
        { value: 'general', label: 'General News', icon: 'fas fa-newspaper', desc: 'Breaking news and current events' },
        { value: 'technology', label: 'Technology', icon: 'fas fa-microchip', desc: 'Tech news, gadgets, and innovation' },
        { value: 'business', label: 'Business', icon: 'fas fa-chart-line', desc: 'Markets, finance, and economy' },
        { value: 'sports', label: 'Sports', icon: 'fas fa-futbol', desc: 'Sports news and updates' },
        { value: 'entertainment', label: 'Entertainment', icon: 'fas fa-film', desc: 'Movies, music, and celebrity news' },
        { value: 'health', label: 'Health', icon: 'fas fa-heartbeat', desc: 'Health and medical news' },
        { value: 'science', label: 'Science', icon: 'fas fa-flask', desc: 'Scientific discoveries and research' },
        { value: 'politics', label: 'Politics', icon: 'fas fa-landmark', desc: 'Political news and government' },
        { value: 'world', label: 'World News', icon: 'fas fa-globe-americas', desc: 'International news and events' }
    ];
    
    return categoryData.map(category => `
        <div class="category-item">
            <label class="category-label">
                <input type="checkbox" name="categories" value="${category.value}" 
                       ${selectedCategories.includes(category.value) ? 'checked' : ''}>
                <div class="category-content">
                    <div class="category-icon">
                        <i class="${category.icon}"></i>
                    </div>
                    <div class="category-info">
                        <span class="category-name">${category.label}</span>
                        <small class="category-desc">${category.desc}</small>
                    </div>
                </div>
            </label>
        </div>
    `).join('');
}

/**
 * Generate popular source tags for quick selection
 */
function generatePopularSourceTags() {
    const popularSources = [
        'BBC', 'CNN', 'Reuters', 'Associated Press', 'The Guardian', 
        'The New York Times', 'The Washington Post', 'NPR', 'Al Jazeera',
        'Bloomberg', 'TechCrunch', 'ESPN', 'The Verge', 'Wired'
    ];
    
    return popularSources.map(source => `
        <span class="source-tag" onclick="addSourceToTextarea('${source}')">
            <i class="fas fa-plus"></i> ${source}
        </span>
    `).join('');
}

/**
 * Add source to textarea
 */
function addSourceToTextarea(source) {
    const textarea = document.getElementById('settingsSources');
    const currentValue = textarea.value.trim();
    const sources = currentValue ? currentValue.split(',').map(s => s.trim()) : [];
    
    if (!sources.includes(source)) {
        sources.push(source);
        textarea.value = sources.join(', ');
        
        // Visual feedback
        const sourceTag = event.target.closest('.source-tag');
        sourceTag.style.background = '#28a745';
        sourceTag.style.color = 'white';
        setTimeout(() => {
            sourceTag.style.background = '';
            sourceTag.style.color = '';
        }, 1000);
    }
}

/**
 * Generate category checkboxes (legacy function for compatibility)
 */
function generateCategoryCheckboxes(selectedCategories) {
    return generateEnhancedCategoryCheckboxes(selectedCategories);
}

/**
 * Update user profile via API
 */
function updateUserProfile() {
    const token = getUserToken();
    const email = document.getElementById('editEmail').value;
    const password = document.getElementById('editPassword').value;

    const updateData = { email };
    if (password.trim()) {
        updateData.password = password;
    }

    fetch('http://localhost:5000/api/user/update', {
        method: 'PUT',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(updateData)
    })
        .then(response => response.json())
        .then(data => {
            if (data.message === 'Profile updated successfully') {
                showMessage('Profile updated successfully!', 'success');
                closeModal('editProfileModal');
                loadUserProfile(); // Refresh profile display
            } else {
                showMessage(data.error || 'Failed to update profile', 'error');
            }
        })
        .catch(error => {
            console.error('Profile update error:', error);
            showMessage('Error updating profile', 'error');
        });
}

/**
 * Update user preferences via API
 */
function updateUserPreferences() {
    const token = getUserToken();
    const language = document.getElementById('settingsLanguage').value;
    const categories = Array.from(document.querySelectorAll('input[name="categories"]:checked'))
        .map(cb => cb.value);
    const sources = document.getElementById('settingsSources').value
        .split(',').map(s => s.trim()).filter(s => s);

    const preferencesData = {
        language,
        categories,
        sources
    };

    fetch('http://localhost:5000/api/user/preferences', {
        method: 'PUT',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(preferencesData)
    })
        .then(response => response.json())
        .then(data => {
            if (data.message === 'Preferences updated successfully') {
                showMessage('Settings saved successfully!', 'success');
                closeModal('settingsModal');
            } else {
                showMessage(data.error || 'Failed to save settings', 'error');
            }
        })
        .catch(error => {
            console.error('Preferences update error:', error);
            showMessage('Error saving settings', 'error');
        });
}

/**
 * Revoke all user tokens
 */
function revokeAllTokens() {
    if (!confirm('Are you sure you want to revoke all sessions? You will need to login again.')) {
        return;
    }

    const token = getUserToken();

    fetch('http://localhost:5000/api/security/revoke-all-tokens', {
        method: 'POST',
        headers: {
            'Authorization': `Bearer ${token}`,
            'Content-Type': 'application/json'
        }
    })
        .then(response => response.json())
        .then(data => {
            showMessage('All sessions revoked. Please login again.', 'info');
            setTimeout(() => {
                localStorage.removeItem('userToken');
                localStorage.removeItem('userData');
                window.location.href = 'index.html';
            }, 2000);
        })
        .catch(error => {
            console.error('Token revocation error:', error);
            showMessage('Error revoking sessions', 'error');
        });
}

/**
 * Close modal
 */
function closeModal(modalId) {
    const modal = document.getElementById(modalId);
    if (modal) {
        modal.remove();
    }
}

// Export functions for use in other scripts if needed
window.dashboardAuth = {
    getUserToken,
    getUserData,
    isLoggedIn,
    handleLogout
};