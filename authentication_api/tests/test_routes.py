"""
Unit tests for core/routes.py module
"""

import pytest
import json
from unittest.mock import patch, MagicMock
from datetime import datetime

from core.models import User, db
from core.utils import hash_password, BLACKLISTED_TOKENS

class TestRegisterRoute:
    """Test /api/register endpoint"""
    
    def test_register_success(self, client, db_session, json_headers):
        """Test successful user registration"""
        user_data = {
            'username': 'newuser',
            'email': 'newuser@example.com',
            'password': 'SecurePass123!',
            'preferred_language': 'en',
            'preferred_categories': 'technology,business',
            'preferred_sources': 'techcrunch,bbc'
        }
        
        response = client.post('/api/register', 
                             data=json.dumps(user_data), 
                             headers=json_headers)
        
        assert response.status_code == 201
        data = response.get_json()
        
        assert data['message'] == 'User registered successfully'
        assert 'token' in data
        assert 'user' in data
        assert data['user']['username'] == 'newuser'
        assert data['user']['email'] == 'newuser@example.com'
        assert 'password_hash' not in data['user']  # Should not expose password
        
        # Verify user was created in database
        user = User.query.filter_by(username='newuser').first()
        assert user is not None
        assert user.email == 'newuser@example.com'
    
    def test_register_missing_required_fields(self, client, db_session, json_headers):
        """Test registration with missing required fields"""
        test_cases = [
            {},  # All fields missing
            {'username': 'testuser'},  # Missing email and password
            {'email': 'test@example.com'},  # Missing username and password
            {'password': 'SecurePass123!'},  # Missing username and email
            {'username': 'testuser', 'email': 'test@example.com'},  # Missing password
        ]
        
        for user_data in test_cases:
            response = client.post('/api/register', 
                                 data=json.dumps(user_data), 
                                 headers=json_headers)
            
            assert response.status_code == 400
            data = response.get_json()
            assert 'error' in data
            assert 'required' in data['error']
    
    def test_register_invalid_username(self, client, db_session, json_headers):
        """Test registration with invalid username"""
        user_data = {
            'username': 'ab',  # Too short
            'email': 'test@example.com',
            'password': 'SecurePass123!'
        }
        
        response = client.post('/api/register', 
                             data=json.dumps(user_data), 
                             headers=json_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'Username must be at least 3 characters' in data['error']
    
    def test_register_invalid_email(self, client, db_session, json_headers):
        """Test registration with invalid email"""
        user_data = {
            'username': 'testuser',
            'email': 'invalid-email',
            'password': 'SecurePass123!'
        }
        
        response = client.post('/api/register', 
                             data=json.dumps(user_data), 
                             headers=json_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'Invalid email format' in data['error']
    
    def test_register_weak_password(self, client, db_session, json_headers):
        """Test registration with weak password"""
        weak_passwords = [
            'short',  # Too short
            'nouppercase123',  # No uppercase
            'NoNumbers',  # No numbers
            '12345678'  # No letters
        ]
        
        for password in weak_passwords:
            user_data = {
                'username': 'testuser',
                'email': 'test@example.com',
                'password': password
            }
            
            response = client.post('/api/register', 
                                 data=json.dumps(user_data), 
                                 headers=json_headers)
            
            assert response.status_code == 400
            data = response.get_json()
            assert 'error' in data
    
    def test_register_duplicate_username(self, client, db_session, created_user, json_headers):
        """Test registration with duplicate username"""
        user_data = {
            'username': created_user.username,  # Same username
            'email': 'different@example.com',
            'password': 'SecurePass123!'
        }
        
        response = client.post('/api/register', 
                             data=json.dumps(user_data), 
                             headers=json_headers)
        
        assert response.status_code == 409
        data = response.get_json()
        assert 'Username already exists' in data['error']
    
    def test_register_duplicate_email(self, client, db_session, created_user, json_headers):
        """Test registration with duplicate email"""
        user_data = {
            'username': 'differentuser',
            'email': created_user.email,  # Same email
            'password': 'SecurePass123!'
        }
        
        response = client.post('/api/register', 
                             data=json.dumps(user_data), 
                             headers=json_headers)
        
        assert response.status_code == 409
        data = response.get_json()
        assert 'Email already registered' in data['error']
    
    def test_register_invalid_categories(self, client, db_session, json_headers):
        """Test registration with invalid categories"""
        user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'SecurePass123!',
            'preferred_categories': 'technology,invalid_category,business'
        }
        
        response = client.post('/api/register', 
                             data=json.dumps(user_data), 
                             headers=json_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'Invalid categories' in data['error']

class TestLoginRoute:
    """Test /api/login endpoint"""
    
    def test_login_success_with_username(self, client, db_session, created_user, sample_user_data, json_headers):
        """Test successful login with username"""
        login_data = {
            'username': sample_user_data['username'],
            'password': sample_user_data['password']
        }
        
        response = client.post('/api/login', 
                             data=json.dumps(login_data), 
                             headers=json_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['message'] == 'Login successful'
        assert 'token' in data
        assert 'user' in data
        assert data['user']['username'] == sample_user_data['username']
        
        # Verify last_login was updated
        user = User.query.get(created_user.id)
        assert user.last_login is not None
    
    def test_login_success_with_email(self, client, db_session, created_user, sample_user_data, json_headers):
        """Test successful login with email"""
        login_data = {
            'username': sample_user_data['email'],  # Using email as username
            'password': sample_user_data['password']
        }
        
        response = client.post('/api/login', 
                             data=json.dumps(login_data), 
                             headers=json_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['message'] == 'Login successful'
        assert 'token' in data
        assert data['user']['email'] == sample_user_data['email']
    
    def test_login_missing_credentials(self, client, db_session, json_headers):
        """Test login with missing credentials"""
        test_cases = [
            {},  # Both missing
            {'username': 'testuser'},  # Missing password
            {'password': 'password'},  # Missing username
        ]
        
        for login_data in test_cases:
            response = client.post('/api/login', 
                                 data=json.dumps(login_data), 
                                 headers=json_headers)
            
            assert response.status_code == 400
            data = response.get_json()
            assert 'Username and password are required' in data['error']
    
    def test_login_invalid_username(self, client, db_session, json_headers):
        """Test login with non-existent username"""
        login_data = {
            'username': 'nonexistent',
            'password': 'password'
        }
        
        response = client.post('/api/login', 
                             data=json.dumps(login_data), 
                             headers=json_headers)
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'Invalid credentials' in data['error']
    
    def test_login_invalid_password(self, client, db_session, created_user, json_headers):
        """Test login with wrong password"""
        login_data = {
            'username': created_user.username,
            'password': 'wrongpassword'
        }
        
        response = client.post('/api/login', 
                             data=json.dumps(login_data), 
                             headers=json_headers)
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'Invalid credentials' in data['error']
    
    def test_login_inactive_user(self, client, db_session, created_user, sample_user_data, json_headers):
        """Test login with inactive user"""
        # Deactivate user
        created_user.is_active = False
        db_session.commit()
        
        login_data = {
            'username': sample_user_data['username'],
            'password': sample_user_data['password']
        }
        
        response = client.post('/api/login', 
                             data=json.dumps(login_data), 
                             headers=json_headers)
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'Account is deactivated' in data['error']

class TestLogoutRoute:
    """Test /api/logout endpoint"""
    
    def test_logout_success(self, client, db_session, auth_headers):
        """Test successful logout"""
        response = client.post('/api/logout', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert 'Logged out successfully' in data['message']
    
    def test_logout_without_token(self, client, db_session):
        """Test logout without authentication token"""
        response = client.post('/api/logout')
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'Token is missing' in data['error']
    
    def test_logout_with_invalid_token(self, client, db_session, invalid_auth_headers):
        """Test logout with invalid token"""
        response = client.post('/api/logout', headers=invalid_auth_headers)
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'invalid or expired' in data['error']

class TestProfileRoute:
    """Test /api/user/profile endpoint"""
    
    def test_get_profile_success(self, client, db_session, auth_headers, created_user):
        """Test successful profile retrieval"""
        response = client.get('/api/user/profile', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert 'user' in data
        assert data['user']['id'] == created_user.id
        assert data['user']['username'] == created_user.username
        assert data['user']['email'] == created_user.email
        assert 'password_hash' not in data['user']
    
    def test_get_profile_without_token(self, client, db_session):
        """Test profile retrieval without token"""
        response = client.get('/api/user/profile')
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'Token is missing' in data['error']
    
    def test_get_profile_with_invalid_token(self, client, db_session, invalid_auth_headers):
        """Test profile retrieval with invalid token"""
        response = client.get('/api/user/profile', headers=invalid_auth_headers)
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'invalid or expired' in data['error']

class TestUpdateUserRoute:
    """Test /api/user/update endpoint"""
    
    def test_update_email_success(self, client, db_session, full_headers, created_user):
        """Test successful email update"""
        update_data = {
            'email': 'newemail@example.com'
        }
        
        response = client.put('/api/user/update', 
                            data=json.dumps(update_data), 
                            headers=full_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['message'] == 'Profile updated successfully'
        assert data['user']['email'] == 'newemail@example.com'
        
        # Verify in database
        user = User.query.get(created_user.id)
        assert user.email == 'newemail@example.com'
    
    def test_update_password_success(self, client, db_session, full_headers, created_user):
        """Test successful password update"""
        update_data = {
            'password': 'NewSecurePass123!'
        }
        
        response = client.put('/api/user/update', 
                            data=json.dumps(update_data), 
                            headers=full_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        assert data['message'] == 'Profile updated successfully'
        
        # Verify password was changed in database
        user = User.query.get(created_user.id)
        assert user.password_hash != created_user.password_hash
    
    def test_update_preferences_success(self, client, db_session, full_headers, created_user):
        """Test successful preferences update"""
        update_data = {
            'preferred_language': 'es',
            'preferred_categories': ['sports', 'entertainment'],
            'preferred_sources': ['espn', 'variety']
        }
        
        response = client.put('/api/user/update', 
                            data=json.dumps(update_data), 
                            headers=full_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['message'] == 'Profile updated successfully'
        assert data['user']['preferred_language'] == 'es'
        assert 'sports' in data['user']['preferred_categories']
        assert 'entertainment' in data['user']['preferred_categories']
    
    def test_update_invalid_email(self, client, db_session, full_headers):
        """Test update with invalid email"""
        update_data = {
            'email': 'invalid-email'
        }
        
        response = client.put('/api/user/update', 
                            data=json.dumps(update_data), 
                            headers=full_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'Invalid email format' in data['error']
    
    def test_update_duplicate_email(self, client, db_session, full_headers):
        """Test update with email already in use"""
        # Create another user
        other_user = User(
            username='otheruser',
            email='other@example.com',
            password_hash=hash_password('password')
        )
        db_session.add(other_user)
        db_session.commit()
        
        update_data = {
            'email': 'other@example.com'  # Try to use other user's email
        }
        
        response = client.put('/api/user/update', 
                            data=json.dumps(update_data), 
                            headers=full_headers)
        
        assert response.status_code == 409
        data = response.get_json()
        assert 'Email already in use' in data['error']
    
    def test_update_weak_password(self, client, db_session, full_headers):
        """Test update with weak password"""
        update_data = {
            'password': 'weak'
        }
        
        response = client.put('/api/user/update', 
                            data=json.dumps(update_data), 
                            headers=full_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'error' in data

class TestPreferencesRoutes:
    """Test preferences-related endpoints"""
    
    def test_get_preferences_success(self, client, db_session, auth_headers, created_user):
        """Test successful preferences retrieval"""
        response = client.get('/api/user/preferences', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert 'preferences' in data
        assert 'language' in data['preferences']
        assert 'categories' in data['preferences']
        assert 'sources' in data['preferences']
        assert isinstance(data['preferences']['categories'], list)
        assert isinstance(data['preferences']['sources'], list)
    
    def test_update_preferences_success(self, client, db_session, full_headers, created_user):
        """Test successful preferences update"""
        update_data = {
            'language': 'fr',
            'categories': ['technology', 'science'],
            'sources': ['techcrunch', 'wired']
        }
        
        response = client.put('/api/user/preferences', 
                            data=json.dumps(update_data), 
                            headers=full_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['message'] == 'Preferences updated successfully'
        assert data['preferences']['language'] == 'fr'
        assert 'technology' in data['preferences']['categories']
        assert 'science' in data['preferences']['categories']
    
    def test_update_preferences_invalid_categories(self, client, db_session, full_headers):
        """Test preferences update with invalid categories"""
        update_data = {
            'categories': ['technology', 'invalid_category']
        }
        
        response = client.put('/api/user/preferences', 
                            data=json.dumps(update_data), 
                            headers=full_headers)
        
        assert response.status_code == 400
        data = response.get_json()
        assert 'Invalid categories' in data['error']

class TestUtilityRoutes:
    """Test utility endpoints"""
    
    def test_get_categories(self, client, db_session):
        """Test categories endpoint"""
        response = client.get('/api/categories')
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert 'categories' in data
        assert isinstance(data['categories'], list)
        assert len(data['categories']) > 0
        assert 'technology' in data['categories']
        assert 'business' in data['categories']
    
    def test_verify_token_success(self, client, db_session, auth_headers, created_user):
        """Test successful token verification"""
        response = client.get('/api/verify-token', headers=auth_headers)
        
        assert response.status_code == 200
        data = response.get_json()
        
        assert data['valid'] is True
        assert data['user_id'] == created_user.id
        assert data['username'] == created_user.username
    
    def test_verify_token_invalid(self, client, db_session, invalid_auth_headers):
        """Test token verification with invalid token"""
        response = client.get('/api/verify-token', headers=invalid_auth_headers)
        
        assert response.status_code == 401
        data = response.get_json()
        assert 'invalid or expired' in data['error']

class TestSecurityRoutes:
    """Test security-related endpoints"""
    
    def test_get_user_sessions_success(self, client, db_session, auth_headers):
        """Test successful user sessions retrieval"""
        response = client.get('/api/user/sessions', headers=auth_headers)
        
        # Should return 200 even if security monitoring is not available
        assert response.status_code == 200
        data = response.get_json()
        
        assert 'user_id' in data
        assert 'active_sessions' in data
        assert 'session_count' in data
        assert isinstance(data['active_sessions'], list)
    
    def test_revoke_all_tokens_success(self, client, db_session, auth_headers):
        """Test successful token revocation"""
        response = client.post('/api/security/revoke-all-tokens', headers=auth_headers)
        
        # Should return 200 or 500 depending on security module availability
        assert response.status_code in [200, 500]
        data = response.get_json()
        
        if response.status_code == 200:
            assert 'All tokens revoked successfully' in data['message']
        else:
            assert 'Token blacklist not available' in data['error']

class TestRouteErrorHandling:
    """Test error handling in routes"""
    
    def test_invalid_json_data(self, client, db_session, json_headers):
        """Test routes with invalid JSON data"""
        response = client.post('/api/register', 
                             data='invalid json', 
                             headers=json_headers)
        
        # Should handle invalid JSON gracefully
        assert response.status_code in [400, 500]
    
    def test_missing_content_type(self, client, db_session):
        """Test routes without proper content type"""
        user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'SecurePass123!'
        }
        
        response = client.post('/api/register', data=json.dumps(user_data))
        
        # Should still work or return appropriate error
        assert response.status_code in [201, 400, 415]
    
    @patch('core.routes.db.session.commit')
    def test_database_error_handling(self, mock_commit, client, db_session, json_headers):
        """Test database error handling"""
        mock_commit.side_effect = Exception("Database error")
        
        user_data = {
            'username': 'testuser',
            'email': 'test@example.com',
            'password': 'SecurePass123!'
        }
        
        response = client.post('/api/register', 
                             data=json.dumps(user_data), 
                             headers=json_headers)
        
        assert response.status_code == 500
        data = response.get_json()
        assert 'error' in data