"""
Unit tests for core/utils.py module
"""

import pytest
import jwt
from datetime import datetime, timedelta
from unittest.mock import patch, MagicMock
from flask import Flask

from core.utils import (
    hash_password, verify_password, validate_password, validate_email,
    generate_jwt, decode_jwt, get_token_from_header, token_required,
    validate_categories, VALID_CATEGORIES, BLACKLISTED_TOKENS
)

class TestPasswordUtilities:
    """Test password-related utility functions"""
    
    def test_hash_password(self):
        """Test password hashing"""
        password = "TestPassword123!"
        hashed = hash_password(password)
        
        assert hashed is not None
        assert hashed != password
        assert len(hashed) > 20  # Hashed passwords are longer
    
    def test_verify_password_correct(self):
        """Test password verification with correct password"""
        password = "TestPassword123!"
        hashed = hash_password(password)
        
        assert verify_password(password, hashed) is True
    
    def test_verify_password_incorrect(self):
        """Test password verification with incorrect password"""
        password = "TestPassword123!"
        wrong_password = "WrongPassword123!"
        hashed = hash_password(password)
        
        assert verify_password(wrong_password, hashed) is False
    
    def test_validate_password_valid(self):
        """Test password validation with valid password"""
        valid_passwords = [
            "TestPass123!",
            "MySecure1Password",
            "Complex9Password",
            "Simple123"
        ]
        
        for password in valid_passwords:
            is_valid, message = validate_password(password)
            assert is_valid is True
            assert message == "Password is valid"
    
    def test_validate_password_too_short(self):
        """Test password validation with too short password"""
        short_password = "Test1"
        is_valid, message = validate_password(short_password)
        
        assert is_valid is False
        assert "at least 8 characters" in message
    
    def test_validate_password_no_letters(self):
        """Test password validation with no letters"""
        no_letters = "12345678"
        is_valid, message = validate_password(no_letters)
        
        assert is_valid is False
        assert "at least one letter" in message
    
    def test_validate_password_no_numbers(self):
        """Test password validation with no numbers"""
        no_numbers = "TestPassword"
        is_valid, message = validate_password(no_numbers)
        
        assert is_valid is False
        assert "at least one number" in message

class TestEmailValidation:
    """Test email validation utility"""
    
    def test_validate_email_valid(self):
        """Test email validation with valid emails"""
        valid_emails = [
            "test@example.com",
            "user.name@domain.co.uk",
            "test123@test-domain.org",
            "user+tag@example.net"
        ]
        
        for email in valid_emails:
            assert validate_email(email) is True
    
    def test_validate_email_invalid(self):
        """Test email validation with invalid emails"""
        invalid_emails = [
            "invalid-email",
            "@domain.com",
            "user@",
            "user@domain",
            "user.domain.com",
            ""
        ]
        
        for email in invalid_emails:
            assert validate_email(email) is False

class TestJWTUtilities:
    """Test JWT-related utility functions"""
    
    def test_generate_jwt(self, app_context):
        """Test JWT token generation"""
        user_id = 123
        username = "testuser"
        
        token = generate_jwt(user_id, username)
        
        assert token is not None
        assert isinstance(token, str)
        assert len(token) > 50  # JWT tokens are long
    
    def test_decode_jwt_valid(self, app_context):
        """Test JWT token decoding with valid token"""
        user_id = 123
        username = "testuser"
        
        token = generate_jwt(user_id, username)
        payload = decode_jwt(token)
        
        assert payload is not None
        assert payload['user_id'] == user_id
        assert payload['username'] == username
        assert 'exp' in payload
        assert 'iat' in payload
    
    def test_decode_jwt_invalid(self, app_context):
        """Test JWT token decoding with invalid token"""
        invalid_token = "invalid.jwt.token"
        payload = decode_jwt(invalid_token)
        
        assert payload is None
    
    def test_decode_jwt_expired(self, app_context, expired_token):
        """Test JWT token decoding with expired token"""
        payload = decode_jwt(expired_token)
        assert payload is None
    
    def test_get_token_from_header_valid(self, app):
        """Test token extraction from valid Authorization header"""
        test_token = "test.jwt.token"
        
        with app.test_request_context(headers={'Authorization': f'Bearer {test_token}'}):
            token = get_token_from_header()
            assert token == test_token
    
    def test_get_token_from_header_invalid_format(self, app):
        """Test token extraction from invalid Authorization header format"""
        with app.test_request_context(headers={'Authorization': 'InvalidFormat'}):
            token = get_token_from_header()
            assert token is None
    
    def test_get_token_from_header_missing(self, app):
        """Test token extraction when Authorization header is missing"""
        with app.test_request_context():
            token = get_token_from_header()
            assert token is None

class TestTokenRequiredDecorator:
    """Test token_required decorator"""
    
    def test_token_required_valid_token(self, app, valid_token):
        """Test token_required decorator with valid token"""
        @token_required
        def protected_route():
            return {"message": "success"}
        
        with app.test_request_context(headers={'Authorization': f'Bearer {valid_token}'}):
            result = protected_route()
            assert result == {"message": "success"}
    
    def test_token_required_missing_token(self, app):
        """Test token_required decorator with missing token"""
        @token_required
        def protected_route():
            return {"message": "success"}
        
        with app.test_request_context():
            result, status_code = protected_route()
            assert status_code == 401
            assert result.json['error'] == 'Token is missing'
    
    def test_token_required_blacklisted_token(self, app, valid_token):
        """Test token_required decorator with blacklisted token"""
        @token_required
        def protected_route():
            return {"message": "success"}
        
        # Add token to blacklist
        BLACKLISTED_TOKENS.add(valid_token)
        
        with app.test_request_context(headers={'Authorization': f'Bearer {valid_token}'}):
            result, status_code = protected_route()
            assert status_code == 401
            assert 'revoked' in result.json['error']
    
    def test_token_required_invalid_token(self, app, invalid_token):
        """Test token_required decorator with invalid token"""
        @token_required
        def protected_route():
            return {"message": "success"}
        
        with app.test_request_context(headers={'Authorization': f'Bearer {invalid_token}'}):
            result, status_code = protected_route()
            assert status_code == 401
            assert 'invalid or expired' in result.json['error']

class TestCategoryValidation:
    """Test category validation utilities"""
    
    def test_validate_categories_valid_string(self):
        """Test category validation with valid string input"""
        categories_string = "technology,business,sports"
        is_valid, result = validate_categories(categories_string)
        
        assert is_valid is True
        assert result == ['technology', 'business', 'sports']
    
    def test_validate_categories_valid_list(self):
        """Test category validation with valid list input"""
        categories_list = ['technology', 'business', 'sports']
        is_valid, result = validate_categories(categories_list)
        
        assert is_valid is True
        assert result == categories_list
    
    def test_validate_categories_invalid(self):
        """Test category validation with invalid categories"""
        invalid_categories = "technology,invalid_category,sports"
        is_valid, result = validate_categories(invalid_categories)
        
        assert is_valid is False
        assert "Invalid categories" in result
        assert "invalid_category" in result
    
    def test_validate_categories_mixed_valid_invalid(self):
        """Test category validation with mix of valid and invalid categories"""
        mixed_categories = ['technology', 'invalid1', 'sports', 'invalid2']
        is_valid, result = validate_categories(mixed_categories)
        
        assert is_valid is False
        assert "Invalid categories" in result
        assert "invalid1" in result
        assert "invalid2" in result
    
    def test_validate_categories_empty(self):
        """Test category validation with empty input"""
        empty_categories = []
        is_valid, result = validate_categories(empty_categories)
        
        assert is_valid is True
        assert result == []
    
    def test_validate_categories_whitespace_handling(self):
        """Test category validation handles whitespace correctly"""
        categories_with_spaces = " technology , business , sports "
        is_valid, result = validate_categories(categories_with_spaces)
        
        assert is_valid is True
        assert result == ['technology', 'business', 'sports']
    
    def test_valid_categories_constant(self):
        """Test that VALID_CATEGORIES constant contains expected categories"""
        expected_categories = [
            'general', 'business', 'entertainment', 'health',
            'science', 'sports', 'technology', 'politics',
            'world', 'national', 'local', 'breaking'
        ]
        
        for category in expected_categories:
            assert category in VALID_CATEGORIES

class TestSecurityIntegration:
    """Test security module integration"""
    
    @patch('core.utils.security_monitor')
    def test_token_required_with_security_monitoring(self, mock_security_monitor, app, valid_token):
        """Test token_required decorator with security monitoring"""
        mock_security_monitor.record_token_usage = MagicMock()
        mock_security_monitor.detect_suspicious_activity = MagicMock(return_value=(False, []))
        
        @token_required
        def protected_route():
            return {"message": "success"}
        
        with app.test_request_context(headers={'Authorization': f'Bearer {valid_token}'}):
            result = protected_route()
            
            # Verify security monitoring was called
            mock_security_monitor.record_token_usage.assert_called_once()
            mock_security_monitor.detect_suspicious_activity.assert_called_once()
            
            assert result == {"message": "success"}
    
    @patch('core.utils.blacklist')
    def test_token_required_with_enhanced_blacklist(self, mock_blacklist, app, valid_token):
        """Test token_required decorator with enhanced blacklist"""
        mock_blacklist.is_blacklisted = MagicMock(return_value=True)
        
        @token_required
        def protected_route():
            return {"message": "success"}
        
        with app.test_request_context(headers={'Authorization': f'Bearer {valid_token}'}):
            result, status_code = protected_route()
            
            # Verify enhanced blacklist was checked
            mock_blacklist.is_blacklisted.assert_called_once_with(valid_token)
            
            assert status_code == 401
            assert 'revoked' in result.json['error']

class TestUtilityEdgeCases:
    """Test edge cases and error handling"""
    
    def test_hash_password_empty_string(self):
        """Test password hashing with empty string"""
        empty_password = ""
        hashed = hash_password(empty_password)
        
        assert hashed is not None
        assert hashed != empty_password
    
    def test_validate_email_edge_cases(self):
        """Test email validation with edge cases"""
        edge_cases = [
            "a@b.co",  # Minimal valid email
            "test@domain-with-hyphens.com",  # Domain with hyphens
            "test.email+tag@example.com",  # Plus sign in local part
        ]
        
        for email in edge_cases:
            assert validate_email(email) is True
    
    def test_validate_categories_none_input(self):
        """Test category validation with None input"""
        is_valid, result = validate_categories(None)
        
        # Should handle None gracefully and return empty list
        assert is_valid is True
        assert result == []
    
    def test_generate_jwt_edge_cases(self, app_context):
        """Test JWT generation with edge case inputs"""
        # Test with string user_id
        token1 = generate_jwt("123", "testuser")
        assert token1 is not None
        
        # Test with special characters in username
        token2 = generate_jwt(123, "test@user.com")
        assert token2 is not None
        
        # Test with empty username
        token3 = generate_jwt(123, "")
        assert token3 is not None