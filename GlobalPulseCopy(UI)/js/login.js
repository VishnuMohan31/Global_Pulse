// Login Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Check if user was redirected after registration
    const urlParams = new URLSearchParams(window.location.search);
    if (urlParams.get('registered') === 'true') {
        showMessage('Account created successfully! Please log in with your credentials.', 'success');
        // Clean up the URL
        window.history.replaceState({}, document.title, window.location.pathname);
    }
    
    const loginForm = document.getElementById('loginForm');
    
    loginForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const email = document.getElementById('email').value;
        const password = document.getElementById('password').value;
        
        // Frontend validation
        if (!validateEmail(email)) {
            showMessage('Please enter a valid email address', 'error');
            return;
        }
        
        if (!validatePassword(password)) {
            showMessage('Password must be at least 6 characters long', 'error');
            return;
        }
        
        // Prepare data for API call
        const loginData = {
            email: email,
            password: password
        };
        
        // Show loading state
        const submitBtn = loginForm.querySelector('button[type="submit"]');
        const originalText = submitBtn.textContent;
        submitBtn.classList.add('btn-loading');
        submitBtn.disabled = true;
        
        // API call to login endpoint
        fetch('/api/auth/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(loginData)
        })
        .then(response => response.json())
        .then(data => {
            if (data.success) {
                // Store user data in localStorage
                localStorage.setItem('userToken', data.data.token);
                localStorage.setItem('userData', JSON.stringify({
                    userId: data.data.userId,
                    fullName: data.data.fullName,
                    email: data.data.email
                }));
                
                showMessage('Login successful!', 'success');
                setTimeout(() => {
                    redirectTo('dashboard.html');
                }, 1000);
            } else {
                showMessage(data.message || 'Login failed', 'error');
            }
        })
        .catch(error => {
            console.error('Login error:', error);
            showMessage('Network error. Please try again.', 'error');
        })
        .finally(() => {
            submitBtn.classList.remove('btn-loading');
            submitBtn.disabled = false;
        });
    });
});