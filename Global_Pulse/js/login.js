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
        
        // Prepare data for API call (Flask API expects username field)
        const loginData = {
            username: email,  // Flask API uses 'username' field for email/username
            password: password
        };
        
        // Show loading state
        const submitBtn = loginForm.querySelector('button[type="submit"]');
        const originalText = submitBtn.textContent;
        submitBtn.classList.add('btn-loading');
        submitBtn.disabled = true;
        
        // API call to Flask login endpoint
        fetch('http://localhost:5000/api/login', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(loginData)
        })
        .then(response => response.json())
        .then(data => {
            if (data.message === 'Login successful') {
                // Store user data in localStorage (Flask API format)
                localStorage.setItem('userToken', data.token);
                localStorage.setItem('userData', JSON.stringify({
                    userId: data.user.id,
                    username: data.user.username,
                    email: data.user.email
                }));
                
                showMessage('Login successful!', 'success');
                setTimeout(() => {
                    redirectTo('dashboard.html');
                }, 1000);
            } else {
                showMessage(data.error || 'Login failed', 'error');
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