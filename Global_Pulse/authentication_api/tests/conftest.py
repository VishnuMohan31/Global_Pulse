"""
Pytest configuration and fixtures for authentication API tests
"""

import pytest
import os
import sys
from datetime import datetime, timedelta

# Add the parent directory to the path so we can import modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.app import create_app
from core.models import db, User
from core.utils import hash_password, generate_jwt

@pytest.fixture(scope='session')
def app():
    """Create application for testing"""
    # Set testing environment
    os.environ['FLASK_ENV'] = 'testing'
    
    app = create_app('testing')
    app.config.update({
        'TESTING': True,
        'SQLALCHEMY_DATABASE_URI': 'sqlite:///:memory:',  # Use in-memory SQLite for tests
        'SECRET_KEY': 'test-secret-key',
        'JWT_SECRET_KEY': 'test-jwt-secret-key',
        'WTF_CSRF_ENABLED': False,
        'DB_NAME': 'test_db'  # Override DB_NAME for testing
    })
    
    return app

@pytest.fixture(scope='session')
def client(app):
    """Create test client"""
    return app.test_client()

@pytest.fixture(scope='session')
def app_context(app):
    """Create application context"""
    with app.app_context():
        yield app

@pytest.fixture(scope='function')
def db_session(app_context):
    """Create database session for each test"""
    db.create_all()
    yield db.session
    db.session.remove()
    db.drop_all()

@pytest.fixture
def sample_user_data():
    """Sample user data for testing"""
    return {
        'username': 'testuser',
        'email': 'test@example.com',
        'password': 'TestPass123!',
        'preferred_language': 'en',
        'preferred_categories': 'technology,business',
        'preferred_sources': 'techcrunch,bbc'
    }

@pytest.fixture
def created_user(db_session, sample_user_data):
    """Create a user in the database for testing"""
    user = User(
        username=sample_user_data['username'],
        email=sample_user_data['email'],
        password_hash=hash_password(sample_user_data['password']),
        preferred_language=sample_user_data['preferred_language'],
        preferred_categories=sample_user_data['preferred_categories'],
        preferred_sources=sample_user_data['preferred_sources']
    )
    db_session.add(user)
    db_session.commit()
    return user

@pytest.fixture
def valid_token(app_context, created_user):
    """Generate a valid JWT token for testing"""
    return generate_jwt(created_user.id, created_user.username)

@pytest.fixture
def expired_token(app_context, created_user):
    """Generate an expired JWT token for testing"""
    import jwt
    from flask import current_app
    from datetime import datetime, timedelta
    
    payload = {
        'user_id': created_user.id,
        'username': created_user.username,
        'exp': datetime.utcnow() - timedelta(hours=1),  # Expired 1 hour ago
        'iat': datetime.utcnow() - timedelta(hours=2)
    }
    
    jwt_key = current_app.config.get('JWT_SECRET_KEY', current_app.config['SECRET_KEY'])
    return jwt.encode(payload, jwt_key, algorithm='HS256')

@pytest.fixture
def invalid_token():
    """Generate an invalid JWT token for testing"""
    return "invalid.jwt.token"

@pytest.fixture
def auth_headers(valid_token):
    """Generate authorization headers with valid token"""
    return {'Authorization': f'Bearer {valid_token}'}

@pytest.fixture
def invalid_auth_headers(invalid_token):
    """Generate authorization headers with invalid token"""
    return {'Authorization': f'Bearer {invalid_token}'}

@pytest.fixture
def json_headers():
    """Generate JSON content type headers"""
    return {'Content-Type': 'application/json'}

@pytest.fixture
def full_headers(auth_headers, json_headers):
    """Generate headers with both auth and content type"""
    return {**auth_headers, **json_headers}

@pytest.fixture(autouse=True)
def clear_blacklist():
    """Clear token blacklist before each test"""
    from core.utils import BLACKLISTED_TOKENS
    BLACKLISTED_TOKENS.clear()
    
    # Also clear security modules if available
    try:
        from security.token_blacklist import blacklist
        blacklist.memory_blacklist.clear()
    except ImportError:
        pass
    
    try:
        from security.security_monitor import security_monitor
        security_monitor.token_usage.clear()
        security_monitor.user_sessions.clear()
    except ImportError:
        pass

@pytest.fixture
def mock_request_context(app):
    """Create a mock request context for testing decorators"""
    with app.test_request_context():
        yield