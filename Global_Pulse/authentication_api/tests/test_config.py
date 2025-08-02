"""
Unit tests for core/config.py module
"""

import pytest
import os
from unittest.mock import patch

from core.config import Config, DevelopmentConfig, ProductionConfig, TestingConfig, config

class TestBaseConfig:
    """Test base Config class"""
    
    def test_config_defaults(self):
        """Test default configuration values"""
        assert Config.SECRET_KEY == 'dev-secret-key-change-in-production'
        assert Config.DB_HOST == 'localhost'
        assert Config.DB_USER == 'root'
        assert Config.DB_PASSWORD == ''
        assert Config.DB_NAME == 'globalpulse_users'
        assert Config.JWT_SECRET_KEY == Config.SECRET_KEY
        assert Config.JWT_ACCESS_TOKEN_EXPIRES == 24 * 60 * 60
        assert Config.API_TITLE == "News Aggregator Authentication API"
        assert Config.API_VERSION == "1.0.0"
        assert Config.BCRYPT_LOG_ROUNDS == 12
    
    @patch.dict(os.environ, {
        'SECRET_KEY': 'test-secret',
        'DB_HOST': 'test-host',
        'DB_USER': 'test-user',
        'DB_PASSWORD': 'test-password',
        'DB_NAME': 'test-db',
        'JWT_SECRET_KEY': 'test-jwt-secret'
    })
    def test_config_from_environment(self):
        """Test configuration loading from environment variables"""
        # Need to reload the module to pick up new environment variables
        import importlib
        from core import config as config_module
        importlib.reload(config_module)
        
        test_config = config_module.Config
        
        assert test_config.SECRET_KEY == 'test-secret'
        assert test_config.DB_HOST == 'test-host'
        assert test_config.DB_USER == 'test-user'
        assert test_config.DB_PASSWORD == 'test-password'
        assert test_config.DB_NAME == 'test-db'
        assert test_config.JWT_SECRET_KEY == 'test-jwt-secret'
    
    def test_validate_config_success(self):
        """Test successful configuration validation"""
        with patch.dict(os.environ, {
            'SECRET_KEY': 'test-secret',
            'DB_HOST': 'localhost',
            'DB_USER': 'root',
            'DB_NAME': 'test_db'
        }):
            assert Config.validate_config() is True
    
    def test_validate_config_missing_vars(self):
        """Test configuration validation with missing variables"""
        with patch.dict(os.environ, {}, clear=True):
            # Clear all environment variables
            with patch.object(Config, 'SECRET_KEY', None):
                with patch.object(Config, 'DB_HOST', None):
                    with pytest.raises(ValueError) as exc_info:
                        Config.validate_config()
                    
                    assert "Missing required environment variables" in str(exc_info.value)

class TestDevelopmentConfig:
    """Test DevelopmentConfig class"""
    
    def test_development_config_inheritance(self):
        """Test that DevelopmentConfig inherits from Config"""
        assert issubclass(DevelopmentConfig, Config)
    
    def test_development_config_values(self):
        """Test development-specific configuration values"""
        assert DevelopmentConfig.DEBUG is True
        assert DevelopmentConfig.TESTING is False
        
        # Should inherit from base config
        assert DevelopmentConfig.API_TITLE == Config.API_TITLE
        assert DevelopmentConfig.BCRYPT_LOG_ROUNDS == Config.BCRYPT_LOG_ROUNDS

class TestProductionConfig:
    """Test ProductionConfig class"""
    
    def test_production_config_inheritance(self):
        """Test that ProductionConfig inherits from Config"""
        assert issubclass(ProductionConfig, Config)
    
    def test_production_config_values(self):
        """Test production-specific configuration values"""
        assert ProductionConfig.DEBUG is False
        assert ProductionConfig.TESTING is False
        assert ProductionConfig.BCRYPT_LOG_ROUNDS == 15  # More secure for production
        
        # Should inherit from base config
        assert ProductionConfig.API_TITLE == Config.API_TITLE

class TestTestingConfig:
    """Test TestingConfig class"""
    
    def test_testing_config_inheritance(self):
        """Test that TestingConfig inherits from Config"""
        assert issubclass(TestingConfig, Config)
    
    def test_testing_config_values(self):
        """Test testing-specific configuration values"""
        assert TestingConfig.DEBUG is True
        assert TestingConfig.TESTING is True
        assert TestingConfig.DB_NAME == 'news_auth_test_db'
        assert TestingConfig.BCRYPT_LOG_ROUNDS == 4  # Faster for tests
        
        # Should inherit from base config
        assert TestingConfig.API_TITLE == Config.API_TITLE

class TestConfigMapping:
    """Test configuration mapping dictionary"""
    
    def test_config_mapping_keys(self):
        """Test that config mapping has expected keys"""
        expected_keys = ['development', 'production', 'testing', 'default']
        
        for key in expected_keys:
            assert key in config
    
    def test_config_mapping_values(self):
        """Test that config mapping has correct values"""
        assert config['development'] == DevelopmentConfig
        assert config['production'] == ProductionConfig
        assert config['testing'] == TestingConfig
        assert config['default'] == DevelopmentConfig
    
    def test_config_mapping_classes(self):
        """Test that config mapping values are classes"""
        for config_class in config.values():
            assert isinstance(config_class, type)
            assert issubclass(config_class, Config)

class TestConfigEdgeCases:
    """Test edge cases and error conditions"""
    
    def test_jwt_secret_key_fallback(self):
        """Test JWT_SECRET_KEY falls back to SECRET_KEY when not set"""
        with patch.dict(os.environ, {'SECRET_KEY': 'main-secret'}, clear=True):
            # Reload config to pick up changes
            import importlib
            from core import config as config_module
            importlib.reload(config_module)
            
            test_config = config_module.Config
            assert test_config.JWT_SECRET_KEY == test_config.SECRET_KEY
    
    def test_empty_environment_variables(self):
        """Test behavior with empty environment variables"""
        with patch.dict(os.environ, {
            'SECRET_KEY': '',
            'DB_HOST': '',
            'DB_USER': '',
            'DB_PASSWORD': '',
            'DB_NAME': ''
        }):
            # Reload config to pick up changes
            import importlib
            from core import config as config_module
            importlib.reload(config_module)
            
            test_config = config_module.Config
            
            # Empty strings should be used as-is
            assert test_config.SECRET_KEY == ''
            assert test_config.DB_HOST == ''
            assert test_config.DB_USER == ''
            assert test_config.DB_PASSWORD == ''
            assert test_config.DB_NAME == ''
    
    def test_config_attribute_access(self):
        """Test accessing configuration attributes"""
        # Test that we can access all expected attributes
        attributes = [
            'SECRET_KEY', 'DB_HOST', 'DB_USER', 'DB_PASSWORD', 'DB_NAME',
            'JWT_SECRET_KEY', 'JWT_ACCESS_TOKEN_EXPIRES', 'API_TITLE',
            'API_VERSION', 'BCRYPT_LOG_ROUNDS'
        ]
        
        for attr in attributes:
            assert hasattr(Config, attr)
            assert getattr(Config, attr) is not None
    
    def test_config_validation_with_partial_env(self):
        """Test configuration validation with partial environment variables"""
        with patch.dict(os.environ, {
            'SECRET_KEY': 'test-secret',
            'DB_HOST': 'localhost'
            # Missing DB_USER and DB_NAME
        }, clear=True):
            # Should still pass because Config class has defaults
            assert Config.validate_config() is True
    
    def test_config_inheritance_chain(self):
        """Test that all config classes properly inherit"""
        configs = [DevelopmentConfig, ProductionConfig, TestingConfig]
        
        for config_class in configs:
            # Should inherit all base attributes
            assert hasattr(config_class, 'SECRET_KEY')
            assert hasattr(config_class, 'API_TITLE')
            assert hasattr(config_class, 'validate_config')
            
            # Should be able to call inherited methods
            assert callable(config_class.validate_config)

class TestConfigSecurity:
    """Test security-related configuration aspects"""
    
    def test_production_security_settings(self):
        """Test that production config has secure settings"""
        assert ProductionConfig.DEBUG is False
        assert ProductionConfig.TESTING is False
        assert ProductionConfig.BCRYPT_LOG_ROUNDS >= 12  # Secure hash rounds
    
    def test_development_vs_production_differences(self):
        """Test key differences between development and production configs"""
        # Debug should be different
        assert DevelopmentConfig.DEBUG != ProductionConfig.DEBUG
        
        # BCRYPT rounds should be different (production more secure)
        assert ProductionConfig.BCRYPT_LOG_ROUNDS > DevelopmentConfig.BCRYPT_LOG_ROUNDS
    
    def test_testing_performance_settings(self):
        """Test that testing config is optimized for performance"""
        assert TestingConfig.BCRYPT_LOG_ROUNDS == 4  # Fast for tests
        assert TestingConfig.TESTING is True
        assert TestingConfig.DB_NAME == 'news_auth_test_db'  # Separate test DB