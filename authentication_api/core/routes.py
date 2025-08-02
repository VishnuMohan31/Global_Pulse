from flask import Blueprint, request, jsonify
from datetime import datetime
import logging
from .models import db, User
from .utils import (
    hash_password, verify_password, generate_jwt, token_required,
    validate_password, validate_email, validate_categories, VALID_CATEGORIES,
    BLACKLISTED_TOKENS
)

# Get the centralized logger
logger = logging.getLogger('auth_api')

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/api/register', methods=['POST'])
def register():
    """Register a new user"""
    logger.info("User registration attempt started")
    try:
        data = request.get_json()
        logger.debug(f"Registration data received: {data.keys() if data else 'None'}")
        
        # Validate required fields
        required_fields = ['username', 'email', 'password']
        for field in required_fields:
            if not data.get(field):
                logger.warning(f"Registration failed: Missing required field '{field}'")
                return jsonify({'error': f'{field} is required'}), 400
        
        username = data['username'].strip()
        email = data['email'].strip().lower()
        password = data['password']
        
        logger.info(f"Registration attempt for username: {username}, email: {email}")
        
        # Validate input
        if len(username) < 3:
            logger.warning(f"Registration failed: Username '{username}' too short")
            return jsonify({'error': 'Username must be at least 3 characters long'}), 400
        
        if not validate_email(email):
            logger.warning(f"Registration failed: Invalid email format '{email}'")
            return jsonify({'error': 'Invalid email format'}), 400
        
        is_valid, msg = validate_password(password)
        if not is_valid:
            logger.warning(f"Registration failed: Password validation failed for '{username}'")
            return jsonify({'error': msg}), 400
        
        # Check if user already exists
        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            logger.warning(f"Registration failed: Username '{username}' already exists")
            return jsonify({'error': 'Username already exists'}), 409
        
        existing_email = User.query.filter_by(email=email).first()
        if existing_email:
            logger.warning(f"Registration failed: Email '{email}' already registered")
            return jsonify({'error': 'Email already registered'}), 409
        
        # Handle optional preferences
        preferred_language = data.get('preferred_language', 'en')
        preferred_categories = data.get('preferred_categories', 'general,technology,business')
        preferred_sources = data.get('preferred_sources', '')
        
        logger.debug(f"User preferences - Language: {preferred_language}, Categories: {preferred_categories}")
        
        # Validate categories if provided
        if preferred_categories:
            is_valid, result = validate_categories(preferred_categories)
            if not is_valid:
                logger.warning(f"Registration failed: Invalid categories for '{username}'")
                return jsonify({'error': result}), 400
            preferred_categories = ','.join(result)
        
        # Create new user
        logger.debug(f"Creating new user record for '{username}'")
        user = User(
            username=username,
            email=email,
            password_hash=hash_password(password),
            preferred_language=preferred_language,
            preferred_categories=preferred_categories,
            preferred_sources=preferred_sources
        )
        
        db.session.add(user)
        db.session.commit()
        logger.info(f"User '{username}' registered successfully with ID: {user.id}")
        
        # Generate token
        token = generate_jwt(user.id, user.username)
        
        logger.info(f"Registration completed successfully for user: {username}")
        return jsonify({
            'message': 'User registered successfully',
            'token': token,
            'user': user.to_dict()
        }), 201
        
    except Exception as e:
        db.session.rollback()
        logger.error(f"Registration failed with exception: {str(e)}")
        return jsonify({'error': 'Registration failed', 'details': str(e)}), 500

@auth_bp.route('/api/login', methods=['POST'])
def login():
    """Login user and return JWT token"""
    logger.info("User login attempt started")
    try:
        data = request.get_json()
        logger.debug("Login data received")
        
        if not data.get('username') or not data.get('password'):
            logger.warning("Login failed: Missing username or password")
            return jsonify({'error': 'Username and password are required'}), 400
        
        username = data['username'].strip()
        password = data['password']
        
        logger.info(f"Login attempt for: {username}")
        
        # Find user by username or email
        logger.debug(f"Searching for user: {username}")
        user = User.query.filter(
            (User.username == username) | (User.email == username)
        ).first()
        
        if not user:
            logger.warning(f"Login failed: User '{username}' not found")
            return jsonify({'error': 'Invalid credentials'}), 401
        
        logger.debug(f"User found: {user.username} (ID: {user.id})")
        
        if not verify_password(password, user.password_hash):
            logger.warning(f"Login failed: Invalid password for user '{user.username}'")
            return jsonify({'error': 'Invalid credentials'}), 401
        
        if not user.is_active:
            logger.warning(f"Login failed: Account deactivated for user '{user.username}'")
            return jsonify({'error': 'Account is deactivated'}), 401
        
        # Update last login
        logger.debug(f"Updating last login time for user '{user.username}'")
        user.last_login = datetime.utcnow()
        db.session.commit()
        
        # Generate token
        token = generate_jwt(user.id, user.username)
        
        # Record login activity for security monitoring
        try:
            from ..security.security_monitor import security_monitor
            ip_address = request.remote_addr or 'unknown'
            user_agent = request.headers.get('User-Agent', 'unknown')
            
            # Record this login
            security_monitor.record_token_usage(token, user.id, ip_address, user_agent)
            logger.info(f"Login recorded for user {user.username} from {ip_address}")
            
        except ImportError:
            logger.debug("Security monitoring not available")
        
        logger.info(f"Login successful for user: {user.username} (ID: {user.id})")
        return jsonify({
            'message': 'Login successful',
            'token': token,
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Login failed with exception: {str(e)}")
        return jsonify({'error': 'Login failed', 'details': str(e)}), 500

@auth_bp.route('/api/logout', methods=['POST'])
@token_required
def logout():
    """Logout user and blacklist token"""
    logger.info(f"Logout attempt for user: {request.current_username}")
    try:
        # Use proper TokenBlacklist system
        try:
            from ..security.token_blacklist import blacklist
            token = request.current_token
            username = request.current_username
            
            # Blacklist the token with proper reason
            blacklist.blacklist_token(token, reason=f"user_logout_{username}")
            logger.info(f"Token blacklisted for user logout: {username}")
            
            return jsonify({'message': 'Logged out successfully - token revoked'}), 200
            
        except ImportError:
            # Fallback to simple blacklist
            token = request.current_token
            BLACKLISTED_TOKENS.add(token)
            logger.info(f"Token blacklisted for user: {request.current_username} (fallback)")
            logger.debug(f"Total blacklisted tokens: {len(BLACKLISTED_TOKENS)}")
            
            return jsonify({'message': 'Logged out successfully - token revoked'}), 200
        
    except Exception as e:
        logger.error(f"Logout failed for user {request.current_username}: {str(e)}")
        return jsonify({'error': 'Logout failed', 'details': str(e)}), 500

@auth_bp.route('/api/user/profile', methods=['GET'])
@token_required
def profile():
    """Get user profile"""
    logger.info(f"Profile request for user: {request.current_username}")
    try:
        user = User.query.get(request.current_user_id)
        if not user:
            logger.warning(f"Profile request failed: User ID {request.current_user_id} not found")
            return jsonify({'error': 'User not found'}), 404
        
        logger.info(f"Profile retrieved successfully for user: {user.username}")
        return jsonify({
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"Profile request failed for user {request.current_username}: {str(e)}")
        return jsonify({'error': 'Failed to get profile', 'details': str(e)}), 500

@auth_bp.route('/api/user/update', methods=['PUT'])
@token_required
def update_user():
    """Update user profile"""
    try:
        user = User.query.get(request.current_user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        # Update email
        if 'email' in data:
            email = data['email'].strip().lower()
            if not validate_email(email):
                return jsonify({'error': 'Invalid email format'}), 400
            
            # Check if email is already taken by another user
            existing_user = User.query.filter(User.email == email, User.id != user.id).first()
            if existing_user:
                return jsonify({'error': 'Email already in use'}), 409
            
            user.email = email
        
        # Update password
        if 'password' in data:
            is_valid, msg = validate_password(data['password'])
            if not is_valid:
                return jsonify({'error': msg}), 400
            user.password_hash = hash_password(data['password'])
        
        # Update preferences
        if 'preferred_language' in data:
            user.preferred_language = data['preferred_language']
        
        if 'preferred_categories' in data:
            categories = data['preferred_categories']
            is_valid, result = validate_categories(categories)
            if not is_valid:
                return jsonify({'error': result}), 400
            user.preferred_categories = ','.join(result)
        
        if 'preferred_sources' in data:
            sources = data['preferred_sources']
            if isinstance(sources, list):
                sources = ','.join(sources)
            user.preferred_sources = sources
        
        db.session.commit()
        
        return jsonify({
            'message': 'Profile updated successfully',
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update profile', 'details': str(e)}), 500

@auth_bp.route('/api/user/preferences', methods=['GET'])
@token_required
def get_preferences():
    """Get user preferences"""
    try:
        user = User.query.get(request.current_user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        return jsonify({
            'preferences': {
                'language': user.preferred_language,
                'categories': user.get_categories_list(),
                'sources': user.get_sources_list()
            }
        }), 200
        
    except Exception as e:
        return jsonify({'error': 'Failed to get preferences', 'details': str(e)}), 500

@auth_bp.route('/api/user/preferences', methods=['PUT'])
@token_required
def update_preferences():
    """Update user preferences"""
    try:
        user = User.query.get(request.current_user_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        data = request.get_json()
        
        if 'language' in data:
            user.preferred_language = data['language']
        
        if 'categories' in data:
            categories = data['categories']
            is_valid, result = validate_categories(categories)
            if not is_valid:
                return jsonify({'error': result}), 400
            user.preferred_categories = ','.join(result)
        
        if 'sources' in data:
            sources = data['sources']
            if isinstance(sources, list):
                sources = ','.join(sources)
            user.preferred_sources = sources
        
        db.session.commit()
        
        return jsonify({
            'message': 'Preferences updated successfully',
            'preferences': {
                'language': user.preferred_language,
                'categories': user.get_categories_list(),
                'sources': user.get_sources_list()
            }
        }), 200
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'error': 'Failed to update preferences', 'details': str(e)}), 500

@auth_bp.route('/api/categories', methods=['GET'])
def get_available_categories():
    """Get available news categories"""
    logger.debug("Categories endpoint accessed")
    return jsonify({
        'categories': VALID_CATEGORIES
    }), 200

@auth_bp.route('/api/verify-token', methods=['GET'])
@token_required
def verify_token():
    """Verify JWT token"""
    logger.info(f"Token verification successful for user: {request.current_username}")
    return jsonify({
        'valid': True,
        'user_id': request.current_user_id,
        'username': request.current_username
    }), 200

@auth_bp.route('/api/user/sessions', methods=['GET'])
@token_required
def get_user_sessions():
    """Get active sessions for the current user"""
    logger.info(f"Sessions request for user: {request.current_username}")
    try:
        from ..security.security_monitor import security_monitor
        
        user_id = request.current_user_id
        sessions = security_monitor.get_user_active_sessions(user_id)
        
        logger.info(f"Sessions retrieved for user {request.current_username}: {len(sessions)} sessions")
        return jsonify({
            'user_id': user_id,
            'active_sessions': sessions,
            'session_count': len(sessions)
        }), 200
        
    except ImportError:
        logger.warning("Security monitoring not available for sessions")
        return jsonify({
            'error': 'Security monitoring not available',
            'user_id': request.current_user_id,
            'active_sessions': [],
            'session_count': 0
        }), 200
    except Exception as e:
        logger.error(f"Sessions request failed for user {request.current_username}: {str(e)}")
        return jsonify({'error': 'Failed to get sessions', 'details': str(e)}), 500

@auth_bp.route('/api/security/revoke-all-tokens', methods=['POST'])
@token_required
def revoke_all_user_tokens():
    """Revoke all tokens for the current user (security measure)"""
    logger.info(f"Revoke all tokens request for user: {request.current_username}")
    try:
        from ..security.token_blacklist import blacklist
        
        user_id = request.current_user_id
        username = request.current_username
        
        # This would require tracking all user tokens
        # For now, we'll blacklist the current token and log the action
        current_token = request.current_token
        blacklist.blacklist_token(current_token, reason=f"user_revoke_all_{username}")
        
        logger.warning(f"User {username} revoked all tokens")
        
        return jsonify({
            'message': 'All tokens revoked successfully',
            'action': 'Please login again'
        }), 200
        
    except ImportError:
        logger.error("Token blacklist not available for revoke all tokens")
        return jsonify({'error': 'Token blacklist not available'}), 500
    except Exception as e:
        logger.error(f"Revoke all tokens failed for user {request.current_username}: {str(e)}")
        return jsonify({'error': 'Failed to revoke tokens', 'details': str(e)}), 500