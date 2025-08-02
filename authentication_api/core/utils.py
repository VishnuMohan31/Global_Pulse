import jwt
import re
import logging
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime, timedelta
from flask import current_app, request, jsonify
from functools import wraps

# Get the centralized logger
logger = logging.getLogger('auth_api')

# Simple in-memory token blacklist
BLACKLISTED_TOKENS = set()

# Password utilities
def hash_password(password):
    """Hash password using Werkzeug"""
    logger.debug("Hashing password")
    hashed = generate_password_hash(password)
    logger.debug("Password hashed successfully")
    return hashed

def verify_password(password, password_hash):
    """Verify password against hash"""
    logger.debug("Verifying password against hash")
    is_valid = check_password_hash(password_hash, password)
    logger.debug(f"Password verification result: {is_valid}")
    return is_valid

def validate_password(password):
    """Validate password strength"""
    logger.debug("Validating password strength")
    if len(password) < 8:
        logger.warning("Password validation failed: too short")
        return False, "Password must be at least 8 characters long"
    if not re.search(r"[A-Za-z]", password):
        logger.warning("Password validation failed: no letters")
        return False, "Password must contain at least one letter"
    if not re.search(r"\d", password):
        logger.warning("Password validation failed: no numbers")
        return False, "Password must contain at least one number"
    logger.debug("Password validation passed")
    return True, "Password is valid"

def validate_email(email):
    """Validate email format"""
    logger.debug(f"Validating email format for: {email}")
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    is_valid = re.match(pattern, email) is not None
    logger.debug(f"Email validation result for {email}: {is_valid}")
    return is_valid

# JWT utilities
def generate_jwt(user_id, username):
    """Generate JWT token for user"""
    logger.info(f"Generating JWT token for user: {username} (ID: {user_id})")
    payload = {
        'user_id': user_id,
        'username': username,
        'exp': datetime.utcnow() + timedelta(hours=24),  # 24 hour expiry
        'iat': datetime.utcnow()
    }
    # Use dedicated JWT secret key for better security
    jwt_key = current_app.config.get('JWT_SECRET_KEY', current_app.config['SECRET_KEY'])
    token = jwt.encode(payload, jwt_key, algorithm='HS256')
    logger.info(f"JWT token generated successfully for user: {username}")
    return token

def decode_jwt(token):
    """Decode and validate JWT token"""
    logger.debug("Decoding JWT token")
    try:
        # Use same JWT secret key for verification
        jwt_key = current_app.config.get('JWT_SECRET_KEY', current_app.config['SECRET_KEY'])
        payload = jwt.decode(token, jwt_key, algorithms=['HS256'])
        logger.debug(f"JWT token decoded successfully for user: {payload.get('username')}")
        return payload
    except jwt.ExpiredSignatureError:
        logger.warning("JWT token expired")
        return None
    except jwt.InvalidTokenError:
        logger.warning("Invalid JWT token")
        return None

def get_token_from_header():
    """Extract JWT token from Authorization header"""
    logger.debug("Extracting JWT token from Authorization header")
    auth_header = request.headers.get('Authorization')
    if auth_header:
        try:
            token = auth_header.split(' ')[1]  # Bearer <token>
            logger.debug("JWT token extracted successfully from header")
            return token
        except IndexError:
            logger.warning("Invalid Authorization header format")
            return None
    logger.debug("No Authorization header found")
    return None

# Decorators
def token_required(f):
    """Decorator to require JWT token for protected routes"""
    @wraps(f)
    def decorated(*args, **kwargs):
        logger.debug(f"Token validation required for endpoint: {f.__name__}")
        token = get_token_from_header()
        
        if not token:
            logger.warning(f"Access denied to {f.__name__}: Token missing")
            return jsonify({'error': 'Token is missing'}), 401
        
        # Check if token is blacklisted using proper TokenBlacklist
        try:
            from ..security.token_blacklist import blacklist
            if blacklist.is_blacklisted(token):
                logger.warning(f"Access denied to {f.__name__}: Token blacklisted (enhanced)")
                return jsonify({'error': 'Token has been revoked'}), 401
        except ImportError:
            # Fallback to simple blacklist
            if token in BLACKLISTED_TOKENS:
                logger.warning(f"Access denied to {f.__name__}: Token blacklisted (fallback)")
                return jsonify({'error': 'Token has been revoked'}), 401
        
        payload = decode_jwt(token)
        if not payload:
            logger.warning(f"Access denied to {f.__name__}: Invalid/expired token")
            return jsonify({'error': 'Token is invalid or expired'}), 401
        
        # Security monitoring for suspicious activity
        try:
            from ..security.security_monitor import security_monitor
            
            ip_address = request.remote_addr or 'unknown'
            user_agent = request.headers.get('User-Agent', 'unknown')
            user_id = payload['user_id']
            
            # Record this token usage
            security_monitor.record_token_usage(token, user_id, ip_address, user_agent)
            
            # Check for suspicious activity
            is_suspicious, reasons = security_monitor.detect_suspicious_activity(
                token, user_id, ip_address, user_agent
            )
            
            if is_suspicious:
                # Log suspicious activity
                logger.warning(f"🚨 SUSPICIOUS ACTIVITY - User {user_id}: {', '.join(reasons)}")
                
                # Optionally blacklist token immediately for high-risk activity
                from ..security.token_blacklist import blacklist
                if "Token used from too many locations" in reasons:
                    blacklist.blacklist_token(token, reason=f"suspicious_activity: {reasons[0]}")
                    logger.error(f"Token auto-blacklisted for user {user_id}: {reasons[0]}")
                    return jsonify({'error': 'Suspicious activity detected - token revoked'}), 401
                
                # For other suspicious activities, just log and continue
                
        except ImportError:
            logger.debug("Security monitoring not available")
        
        # Add user info to request context
        request.current_user_id = payload['user_id']
        request.current_username = payload['username']
        request.current_token = token  # Store token for potential blacklisting
        
        logger.info(f"Access granted to {f.__name__} for user: {payload['username']} (ID: {payload['user_id']})")
        return f(*args, **kwargs)
    return decorated

# News categories validation
VALID_CATEGORIES = [
    'general', 'business', 'entertainment', 'health', 
    'science', 'sports', 'technology', 'politics',
    'world', 'national', 'local', 'breaking'
]

def validate_categories(categories):
    """Validate news categories"""
    logger.debug(f"Validating categories: {categories}")
    
    # Handle None input
    if categories is None:
        return True, []
    
    if isinstance(categories, str):
        categories = [cat.strip() for cat in categories.split(',')]
    
    # Handle empty list
    if not categories:
        return True, []
    
    invalid_cats = [cat for cat in categories if cat not in VALID_CATEGORIES]
    if invalid_cats:
        logger.warning(f"Invalid categories found: {invalid_cats}")
        return False, f"Invalid categories: {', '.join(invalid_cats)}"
    
    logger.debug(f"Categories validation passed: {categories}")
    return True, categories