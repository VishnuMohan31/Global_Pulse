// Create Account Page JavaScript

document.addEventListener('DOMContentLoaded', function() {
    // Password matching validation elements
    const passwordInput = document.getElementById('newPassword');
    const confirmPasswordInput = document.getElementById('confirmPassword');
    const passwordMatchError = document.getElementById('passwordMatchError');
    
    function checkPasswordMatch() {
        const password = passwordInput.value;
        const confirmPassword = confirmPasswordInput.value;
        
        console.log('Checking password match:', password, confirmPassword); // Debug log
        
        if (confirmPassword.length > 0) {
            if (password !== confirmPassword) {
                if (passwordMatchError) {
                    passwordMatchError.style.display = 'block';
                }
                confirmPasswordInput.style.borderColor = 'var(--error-color)';
                return false;
            } else {
                if (passwordMatchError) {
                    passwordMatchError.style.display = 'none';
                }
                confirmPasswordInput.style.borderColor = 'var(--success-color)';
                return true;
            }
        } else {
            if (passwordMatchError) {
                passwordMatchError.style.display = 'none';
            }
            confirmPasswordInput.style.borderColor = '';
            return true;
        }
    }
    
    // Add event listeners for password matching
    passwordInput.addEventListener('input', checkPasswordMatch);
    confirmPasswordInput.addEventListener('input', checkPasswordMatch);
    
    // Form submission
    const createAccountForm = document.getElementById('createAccountForm');
    
    createAccountForm.addEventListener('submit', function(e) {
        e.preventDefault();
        
        const fullName = document.getElementById('fullName').value;
        const emailAddress = document.getElementById('emailAddress').value;
        const newPassword = document.getElementById('newPassword').value;
        const confirmPassword = document.getElementById('confirmPassword').value;
        const agreeTerms = document.getElementById('agreeTerms').checked;
        
        // Frontend validation
        if (fullName.trim().length < 2) {
            showMessage('Please enter your full name', 'error');
            return;
        }
        
        if (!validateEmail(emailAddress)) {
            showMessage('Please enter a valid email address', 'error');
            return;
        }
        
        if (!validatePassword(newPassword)) {
            showMessage('Password must be at least 6 characters with uppercase, lowercase, and number', 'error');
            return;
        }
        
        if (newPassword !== confirmPassword) {
            showMessage('Passwords do not match', 'error');
            passwordMatchError.style.display = 'block';
            confirmPasswordInput.style.borderColor = 'var(--error-color)';
            return;
        }
        
        if (!agreeTerms) {
            showMessage('Please agree to the Terms of Service', 'error');
            return;
        }
        
        // Prepare data for API call (Flask API format)
        const registrationData = {
            username: fullName,  // Flask API uses 'username' field
            email: emailAddress,
            password: newPassword
        };
        
        // Show loading state
        const submitBtn = createAccountForm.querySelector('button[type="submit"]');
        const originalText = submitBtn.textContent;
        submitBtn.textContent = 'Creating Account...';
        submitBtn.disabled = true;
        
        // API call to Flask registration endpoint
        fetch('http://localhost:5000/api/register', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify(registrationData)
        })
        .then(response => response.json())
        .then(data => {
            if (data.message === 'User registered successfully') {
                // Don't store tokens - user needs to login explicitly
                showMessage('Account created successfully! Redirecting to login...', 'success');
                setTimeout(() => {
                    // Redirect to login page with success message
                    window.location.href = 'index.html?registered=true';
                }, 1500);
            } else {
                showMessage(data.error || 'Registration failed', 'error');
            }
        })
        .catch(error => {
            console.error('Registration error:', error);
            showMessage('Network error. Please try again.', 'error');
        })
        .finally(() => {
            submitBtn.textContent = originalText;
            submitBtn.disabled = false;
        });
    });
});