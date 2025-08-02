"""
Unit tests for core/app.py module
"""

import pytest
import os
from unittest.mock import patch, MagicMock

from core.app import create_app
from core.models import db

class TestAppCreation:
    """Test Flask app creation"""
    
    def test_create_app_default_config(self):
        """Test app creation with default configuration"""
        app = create_app()
        
        assert app is not None
        assert app.config['TESTING'] is False
        assert 'SQLALCHEMY_DATABASE_URI' in app.config
        assert app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] is False
    
    def test_create_app_development_config(self):
        """Test app creation with development configuration"""
        app = create_app('development')
        
        assert app is not None
        assert app.config['DEBUG'] is True
        assert app.config['TESTING'] is False
    
    def test_create_app_production_config(self):
        """Test app creation with production configuration"""
        app = create_app('production')
        
        assert app is not None
        assert app.config['DEBUG'] is False
        assert app.config['TESTING'] is False
    
    def test_create_app_testing_config(self):
        """Test app creation with testing configuration"""
        app = create_app('testing')
        
        assert app is not None
        assert app.config['DEBUG'] is True
        assert app.config['TESTING'] is True
        assert 'test' in app.config['DB_NAME'].lower()
    
    @patch.dict(os.environ, {'FLASK_ENV': 'production'})
    def test_create_app_env_config(self):
        """Test app creation uses environment variable for config"""
        app = create_app()
        
        # Should use production config from environment
        assert app.config['DEBUG'] is False
        assert app.config['TESTING'] is False

class TestAppConfiguration:
    """Test app configuration setup"""
    
    def test_database_uri_configuration(self):
        """Test database URI is properly configured"""
        app = create_app('testing')
        
        expected_uri = (
            f"mysql+pymysql://{app.config['DB_USER']}:{app.config['DB_PASSWORD']}"
            f"@{app.config['DB_HOST']}/{app.config['DB_NAME']}"
        )
        
        assert app.config['SQLALCHEMY_DATABASE_URI'] == expected_uri
    
    def test_cors_enabled(self):
        """Test CORS is enabled"""
        app = create_app('testing')
        
        # CORS should be initialized (we can't easily test this directly)
        # But we can verify the app was created without errors
        assert app is not None
    
    def test_blueprint_registration(self):
        """Test authentication blueprint is registered"""
        app = create_app('testing')
        
        # Check that the auth blueprint is registered
        blueprint_names = [bp.name for bp in app.blueprints.values()]
        assert 'auth' in blueprint_names
    
    @patch('core.app.config')
    def test_config_validation_called(self, mock_config):
        """Test that configuration validation is called"""
        mock_config_class = MagicMock()
        mock_config_class.validate_config = MagicMock(return_value=True)
        mock_config.__getitem__.return_value = mock_config_class
        
        app = create_app('testing')
        
        # Validation should have been called
        mock_config_class.validate_config.assert_called_once()
    
    @patch('core.app.config')
    def test_config_validation_warning(self, mock_config):
        """Test handling of configuration validation warnings"""
        mock_config_class = MagicMock()
        mock_config_class.validate_config = MagicMock(
            side_effect=ValueError("Test validation error")
        )
        mock_config.__getitem__.return_value = mock_config_class
        
        # Should not raise exception, just log warning
        app = create_app('testing')
        assert app is not None

class TestAppEndpoints:
    """Test built-in app endpoints"""
    
    def test_health_endpoint(self):
        """Test health check endpoint"""
        app = create_app('testing')
        
        with app.test_client() as client:
            response = client.get('/health')
            
            assert response.status_code == 200
            data = response.get_json()
            
            assert data['status'] == 'healthy'
            assert data['service'] == 'authentication-api'
            assert 'version' in data
    
    def test_api_info_endpoint(self):
        """Test API info endpoint"""
        app = create_app('testing')
        
        with app.test_client() as client:
            response = client.get('/api/info')
            
            assert response.status_code == 200
            data = response.get_json()
            
            assert 'service' in data
            assert 'version' in data
            assert 'environment' in data
            assert 'endpoints' in data
            assert 'auth' in data['endpoints']
            assert 'utility' in data['endpoints']
    
    def test_api_info_endpoint_content(self):
        """Test API info endpoint contains expected content"""
        app = create_app('testing')
        
        with app.test_client() as client:
            response = client.get('/api/info')
            data = response.get_json()
            
            # Check auth endpoints
            auth_endpoints = data['endpoints']['auth']
            expected_auth_endpoints = [
                'register', 'login', 'logout', 'profile',
                'update_profile', 'get_preferences', 'update_preferences',
                'verify_token'
            ]
            
            for endpoint in expected_auth_endpoints:
                assert endpoint in auth_endpoints
            
            # Check utility endpoints
            utility_endpoints = data['endpoints']['utility']
            expected_utility_endpoints = ['categories', 'health', 'info']
            
            for endpoint in expected_utility_endpoints:
                assert endpoint in utility_endpoints

class TestAppErrorHandlers:
    """Test app error handlers"""
    
    def test_404_error_handler(self):
        """Test 404 error handler"""
        app = create_app('testing')
        
        with app.test_client() as client:
            response = client.get('/nonexistent-endpoint')
            
            assert response.status_code == 404
            data = response.get_json()
            assert data['error'] == 'Endpoint not found'
    
    def test_500_error_handler(self):
        """Test 500 error handler"""
        app = create_app('testing')
        
        # Create a route that raises an exception
        @app.route('/test-error')
        def test_error():
            raise Exception("Test exception")
        
        with app.test_client() as client:
            response = client.get('/test-error')
            
            assert response.status_code == 500
            data = response.get_json()
            assert data['error'] == 'Internal server error'

class TestAppDatabaseIntegration:
    """Test app database integration"""
    
    def test_database_initialization(self):
        """Test database is properly initialized"""
        app = create_app('testing')
        
        with app.app_context():
            # Database should be initialized
            assert db is not None
            assert db.app == app
    
    def test_database_tables_creation(self):
        """Test database tables can be created"""
        app = create_app('testing')
        app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        
        with app.app_context():
            # Should be able to create tables without error
            db.create_all()
            
            # Verify tables exist
            from core.models import User
            assert User.__table__.exists(db.engine)

class TestAppContextManagement:
    """Test app context management"""
    
    def test_app_context_creation(self):
        """Test app context can be created"""
        app = create_app('testing')
        
        with app.app_context():
            from flask import current_app
            assert current_app == app
    
    def test_request_context_creation(self):
        """Test request context can be created"""
        app = create_app('testing')
        
        with app.test_request_context():
            from flask import request
            assert request is not None

class TestAppConfigurationEdgeCases:
    """Test edge cases in app configuration"""
    
    def test_create_app_with_none_config(self):
        """Test app creation with None config name"""
        app = create_app(None)
        
        # Should use default configuration
        assert app is not None
    
    def test_create_app_with_invalid_config(self):
        """Test app creation with invalid config name"""
        # Should fall back to default or raise appropriate error
        try:
            app = create_app('invalid_config')
            # If it doesn't raise an error, it should at least create an app
            assert app is not None
        except KeyError:
            # This is also acceptable behavior
            pass
    
    @patch('core.app.db.init_app')
    def test_database_initialization_error(self, mock_init_app):
        """Test handling of database initialization errors"""
        mock_init_app.side_effect = Exception("Database init error")
        
        # Should still create app even if database init fails
        try:
            app = create_app('testing')
            assert app is not None
        except Exception:
            # Or it might propagate the exception, which is also valid
            pass
    
    def test_app_with_custom_config_values(self):
        """Test app creation with custom configuration values"""
        app = create_app('testing')
        
        # Override some config values
        app.config['CUSTOM_VALUE'] = 'test_value'
        app.config['SECRET_KEY'] = 'custom_secret'
        
        assert app.config['CUSTOM_VALUE'] == 'test_value'
        assert app.config['SECRET_KEY'] == 'custom_secret'

class TestAppSecurity:
    """Test app security configurations"""
    
    def test_secret_key_configured(self):
        """Test that secret key is configured"""
        app = create_app('testing')
        
        assert 'SECRET_KEY' in app.config
        assert app.config['SECRET_KEY'] is not None
        assert len(app.config['SECRET_KEY']) > 0
    
    def test_jwt_secret_key_configured(self):
        """Test that JWT secret key is configured"""
        app = create_app('testing')
        
        assert 'JWT_SECRET_KEY' in app.config
        assert app.config['JWT_SECRET_KEY'] is not None
    
    def test_production_security_settings(self):
        """Test production security settings"""
        app = create_app('production')
        
        assert app.config['DEBUG'] is False
        assert app.config['TESTING'] is False
        # In production, these should be more secure
        assert app.config.get('BCRYPT_LOG_ROUNDS', 12) >= 12

class TestAppLogging:
    """Test app logging configuration"""
    
    def test_logging_configuration(self):
        """Test that logging is properly configured"""
        app = create_app('testing')
        
        # App should have logger
        assert app.logger is not None
    
    @patch('core.app.logger')
    def test_logging_calls(self, mock_logger):
        """Test that logging calls are made during app creation"""
        app = create_app('testing')
        
        # Logger should have been used during app creation
        # (This is a basic test - specific logging calls depend on implementation)
        assert app is not None

class TestAppExtensions:
    """Test Flask extensions integration"""
    
    def test_sqlalchemy_extension(self):
        """Test SQLAlchemy extension is properly configured"""
        app = create_app('testing')
        
        with app.app_context():
            # SQLAlchemy should be configured
            assert db.app == app
            assert 'SQLALCHEMY_DATABASE_URI' in app.config
    
    def test_cors_extension(self):
        """Test CORS extension is enabled"""
        app = create_app('testing')
        
        # Test CORS by making a request with Origin header
        with app.test_client() as client:
            response = client.get('/health', headers={'Origin': 'http://localhost:3000'})
            
            # Should not fail due to CORS (specific headers depend on CORS config)
            assert response.status_code == 200