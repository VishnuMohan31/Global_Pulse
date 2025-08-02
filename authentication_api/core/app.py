import os
import logging
from flask import Flask
from flask_cors import CORS
from .config import config
from .models import db
from .routes import auth_bp

# Get the centralized logger
logger = logging.getLogger('auth_api')

def create_app(config_name=None):
    """Application factory pattern for creating Flask app."""
    logger.info("Starting Flask app creation")
    
    # Determine configuration
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    logger.info(f"Using configuration: {config_name}")
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    logger.debug("Configuration loaded successfully")
    
    # Validate configuration
    try:
        config[config_name].validate_config()
        logger.debug("Configuration validation passed")
    except ValueError as e:
        logger.warning(f"Configuration validation warning: {e}")
        print(f"⚠️  Configuration Warning: {e}")
    
    # Configure SQLAlchemy database URI - MySQL Only
    db_uri = (
        f"mysql+pymysql://{app.config['DB_USER']}:{app.config['DB_PASSWORD']}"
        f"@{app.config['DB_HOST']}/{app.config['DB_NAME']}"
    )
    app.config['SQLALCHEMY_DATABASE_URI'] = db_uri
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    logger.info(f"Database URI configured for: {app.config['DB_NAME']}")
    print(f"🗄️  Using MySQL database: {app.config['DB_NAME']}")
    
    # Initialize extensions
    logger.debug("Initializing Flask extensions")
    db.init_app(app)
    CORS(app)  # Enable CORS for frontend integration
    logger.debug("Extensions initialized successfully")
    
    # Register blueprints
    logger.debug("Registering authentication blueprint")
    app.register_blueprint(auth_bp)
    logger.debug("Blueprint registered successfully")
    
    # Note: Database tables will be created in run.py
    
    # Health check endpoint
    @app.route('/health')
    def health_check():
        logger.debug("Health check endpoint accessed")
        return {
            'status': 'healthy', 
            'service': 'authentication-api',
            'version': app.config.get('API_VERSION', '1.0.0')
        }, 200
    
    # API info endpoint
    @app.route('/api/info')
    def api_info():
        logger.debug("API info endpoint accessed")
        return {
            'service': app.config.get('API_TITLE', 'News Aggregator Authentication API'),
            'version': app.config.get('API_VERSION', '1.0.0'),
            'environment': config_name,
            'endpoints': {
                'auth': {
                    'register': 'POST /api/register',
                    'login': 'POST /api/login',
                    'logout': 'POST /api/logout',
                    'profile': 'GET /api/user/profile',
                    'update_profile': 'PUT /api/user/update',
                    'get_preferences': 'GET /api/user/preferences',
                    'update_preferences': 'PUT /api/user/preferences',
                    'verify_token': 'GET /api/verify-token'
                },
                'utility': {
                    'categories': 'GET /api/categories',
                    'health': 'GET /health',
                    'info': 'GET /api/info'
                }
            },
            'documentation': 'See API_DOCUMENTATION.md for detailed usage'
        }, 200
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        logger.warning(f"404 error: {error}")
        return {'error': 'Endpoint not found'}, 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"500 error: {error}")
        return {'error': 'Internal server error'}, 500
    
    logger.info("Flask app created successfully")
    return app