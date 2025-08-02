"""
Unit tests for core/models.py module
"""

import pytest
from datetime import datetime
from core.models import User, db

class TestUserModel:
    """Test User model functionality"""
    
    def test_user_creation(self, db_session):
        """Test basic user creation"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password',
            preferred_language='en',
            preferred_categories='technology,business',
            preferred_sources='techcrunch,bbc'
        )
        
        db_session.add(user)
        db_session.commit()
        
        assert user.id is not None
        assert user.username == 'testuser'
        assert user.email == 'test@example.com'
        assert user.password_hash == 'hashed_password'
        assert user.preferred_language == 'en'
        assert user.preferred_categories == 'technology,business'
        assert user.preferred_sources == 'techcrunch,bbc'
        assert user.is_active is True
        assert user.created_at is not None
        assert user.last_login is None
    
    def test_user_defaults(self, db_session):
        """Test user creation with default values"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password'
        )
        
        db_session.add(user)
        db_session.commit()
        
        assert user.preferred_language == 'en'
        assert user.preferred_categories == 'general,technology,business'
        assert user.preferred_sources is None
        assert user.is_active is True
        assert isinstance(user.created_at, datetime)
    
    def test_user_repr(self, db_session):
        """Test user string representation"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password'
        )
        
        db_session.add(user)
        db_session.commit()
        
        assert repr(user) == '<User testuser>'
    
    def test_user_to_dict(self, db_session):
        """Test user to_dict method"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password',
            preferred_language='es',
            preferred_categories='sports,entertainment',
            preferred_sources='espn,variety'
        )
        
        db_session.add(user)
        db_session.commit()
        
        user_dict = user.to_dict()
        
        assert isinstance(user_dict, dict)
        assert user_dict['id'] == user.id
        assert user_dict['username'] == 'testuser'
        assert user_dict['email'] == 'test@example.com'
        assert user_dict['preferred_language'] == 'es'
        assert user_dict['preferred_categories'] == ['sports', 'entertainment']
        assert user_dict['preferred_sources'] == ['espn', 'variety']
        assert user_dict['is_active'] is True
        assert 'password_hash' not in user_dict  # Should not expose password hash
        assert user_dict['created_at'] is not None
        assert user_dict['last_login'] is None
    
    def test_user_to_dict_with_last_login(self, db_session):
        """Test user to_dict method with last_login set"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password'
        )
        user.last_login = datetime.utcnow()
        
        db_session.add(user)
        db_session.commit()
        
        user_dict = user.to_dict()
        
        assert user_dict['last_login'] is not None
        assert isinstance(user_dict['last_login'], str)  # Should be ISO format string
    
    def test_get_categories_list(self, db_session):
        """Test get_categories_list method"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password',
            preferred_categories='technology,business,sports'
        )
        
        db_session.add(user)
        db_session.commit()
        
        categories = user.get_categories_list()
        
        assert isinstance(categories, list)
        assert categories == ['technology', 'business', 'sports']
    
    def test_get_categories_list_empty(self, db_session):
        """Test get_categories_list method with empty categories"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password',
            preferred_categories=''
        )
        
        db_session.add(user)
        db_session.commit()
        
        categories = user.get_categories_list()
        
        assert isinstance(categories, list)
        assert categories == ['']  # Empty string splits to list with empty string
    
    def test_get_categories_list_none(self, db_session):
        """Test get_categories_list method with None categories"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password',
            preferred_categories=None
        )
        
        db_session.add(user)
        db_session.commit()
        
        categories = user.get_categories_list()
        
        assert isinstance(categories, list)
        assert categories == []
    
    def test_get_sources_list(self, db_session):
        """Test get_sources_list method"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password',
            preferred_sources='techcrunch,bbc,cnn'
        )
        
        db_session.add(user)
        db_session.commit()
        
        sources = user.get_sources_list()
        
        assert isinstance(sources, list)
        assert sources == ['techcrunch', 'bbc', 'cnn']
    
    def test_get_sources_list_empty(self, db_session):
        """Test get_sources_list method with empty sources"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password',
            preferred_sources=''
        )
        
        db_session.add(user)
        db_session.commit()
        
        sources = user.get_sources_list()
        
        assert isinstance(sources, list)
        assert sources == ['']  # Empty string splits to list with empty string
    
    def test_get_sources_list_none(self, db_session):
        """Test get_sources_list method with None sources"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password',
            preferred_sources=None
        )
        
        db_session.add(user)
        db_session.commit()
        
        sources = user.get_sources_list()
        
        assert isinstance(sources, list)
        assert sources == []
    
    def test_user_unique_constraints(self, db_session):
        """Test user unique constraints"""
        # Create first user
        user1 = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password'
        )
        db_session.add(user1)
        db_session.commit()
        
        # Try to create user with same username
        user2 = User(
            username='testuser',  # Same username
            email='different@example.com',
            password_hash='hashed_password'
        )
        db_session.add(user2)
        
        with pytest.raises(Exception):  # Should raise integrity error
            db_session.commit()
        
        db_session.rollback()
        
        # Try to create user with same email
        user3 = User(
            username='differentuser',
            email='test@example.com',  # Same email
            password_hash='hashed_password'
        )
        db_session.add(user3)
        
        with pytest.raises(Exception):  # Should raise integrity error
            db_session.commit()
    
    def test_user_nullable_fields(self, db_session):
        """Test user creation with nullable fields"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password',
            preferred_sources=None,  # This should be allowed
            last_login=None  # This should be allowed
        )
        
        db_session.add(user)
        db_session.commit()
        
        assert user.preferred_sources is None
        assert user.last_login is None
    
    def test_user_required_fields(self, db_session):
        """Test user creation fails without required fields"""
        # Test missing username
        with pytest.raises(Exception):
            user = User(
                email='test@example.com',
                password_hash='hashed_password'
            )
            db_session.add(user)
            db_session.commit()
        
        db_session.rollback()
        
        # Test missing email
        with pytest.raises(Exception):
            user = User(
                username='testuser',
                password_hash='hashed_password'
            )
            db_session.add(user)
            db_session.commit()
        
        db_session.rollback()
        
        # Test missing password_hash
        with pytest.raises(Exception):
            user = User(
                username='testuser',
                email='test@example.com'
            )
            db_session.add(user)
            db_session.commit()

class TestUserModelEdgeCases:
    """Test edge cases for User model"""
    
    def test_user_with_special_characters(self, db_session):
        """Test user creation with special characters"""
        user = User(
            username='test_user-123',
            email='test+tag@example-domain.co.uk',
            password_hash='hashed_password',
            preferred_categories='technology,business',
            preferred_sources='tech-crunch,bbc-news'
        )
        
        db_session.add(user)
        db_session.commit()
        
        assert user.username == 'test_user-123'
        assert user.email == 'test+tag@example-domain.co.uk'
        assert user.preferred_sources == 'tech-crunch,bbc-news'
    
    def test_user_with_long_strings(self, db_session):
        """Test user creation with long strings"""
        long_categories = ','.join(['category' + str(i) for i in range(50)])
        long_sources = ','.join(['source' + str(i) for i in range(50)])
        
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password',
            preferred_categories=long_categories,
            preferred_sources=long_sources
        )
        
        db_session.add(user)
        db_session.commit()
        
        assert len(user.get_categories_list()) == 50
        assert len(user.get_sources_list()) == 50
    
    def test_user_to_dict_datetime_formatting(self, db_session):
        """Test that datetime fields are properly formatted in to_dict"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password'
        )
        
        # Set specific datetime
        test_datetime = datetime(2024, 1, 1, 12, 0, 0)
        user.created_at = test_datetime
        user.last_login = test_datetime
        
        db_session.add(user)
        db_session.commit()
        
        user_dict = user.to_dict()
        
        # Check ISO format
        assert user_dict['created_at'] == test_datetime.isoformat()
        assert user_dict['last_login'] == test_datetime.isoformat()
    
    def test_user_boolean_fields(self, db_session):
        """Test user boolean fields"""
        user = User(
            username='testuser',
            email='test@example.com',
            password_hash='hashed_password',
            is_active=False
        )
        
        db_session.add(user)
        db_session.commit()
        
        assert user.is_active is False
        
        user_dict = user.to_dict()
        assert user_dict['is_active'] is False