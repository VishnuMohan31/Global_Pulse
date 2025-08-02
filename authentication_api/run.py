#!/usr/bin/env python3
"""
Authentication API - Main Startup Script
Run this file to start the authentication service
"""

import os
import sys
import logging

def main():
    """Main startup function"""
    print("🚀 Starting Authentication API...")
    
    # Initialize logging first
    from core.database_setup import setup_logging
    logger = setup_logging()
    logger.info("Authentication API startup initiated")
    
    # Check if .env exists, create if not
    if not os.path.exists('.env'):
        logger.warning(".env file not found, creating default configuration")
        print("⚠️  .env file not found. Creating default configuration...")
        
        default_env = """# Authentication API Configuration
SECRET_KEY=auth-api-secret-key-change-in-production
FLASK_ENV=development

# Database Configuration - MySQL Only
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=
DB_NAME=news_auth_db

# JWT Configuration
JWT_SECRET_KEY=jwt-secret-key-change-in-production

# API Configuration
API_PORT=5000
API_HOST=0.0.0.0"""
        
        with open('.env', 'w') as f:
            f.write(default_env)
        logger.info("Default .env file created successfully")
        print("✅ Created default .env file")
    else:
        logger.info(".env file found and loaded")
    
    try:
        # Import after setting up the path
        logger.debug("Importing core modules")
        from core.database_setup import create_mysql_database
        from core.app import create_app
        from core.models import db
        
        # Setup MySQL database first
        logger.info("Starting MySQL database setup")
        print("🗄️  Setting up MySQL database...")
        if not create_mysql_database():
            logger.error("MySQL database setup failed")
            print("❌ Failed to setup MySQL database")
            print("💡 Make sure MySQL server is running: net start mysql80")
            return
        
        # Create Flask app
        logger.info("Creating Flask application")
        app = create_app()
        
        # Setup database tables
        logger.info("Creating database tables")
        with app.app_context():
            db.create_all()
            logger.info("Database tables created successfully")
            print("✅ Database tables created successfully")
        
        logger.info("API server ready to start")
        print("📍 API available at: http://localhost:5000")
        print("📋 API info: http://localhost:5000/api/info")
        print("❤️  Health check: http://localhost:5000/health")
        print("📄 Logs available in: logs/auth_api_YYYYMMDD.log")
        print("\n🔗 Key endpoints:")
        print("   POST /api/register - Register user")
        print("   POST /api/login - Login user")
        print("   GET  /api/user/profile - Get profile (requires token)")
        print("   POST /api/logout - Logout user")
        print("\n🧪 Test the API: python test.py")
        print("\n" + "="*50)
        
        # Start the Flask app
        logger.info("Starting Flask development server")
        app.run(
            debug=True,
            host='0.0.0.0',
            port=5000
        )
        
    except Exception as e:
        logger.error(f"Failed to start API: {str(e)}")
        print(f"❌ Failed to start API: {e}")
        print("\n🔧 Troubleshooting:")
        print("   - Install requirements: pip install -r requirements.txt")
        print("   - Check .env configuration")
        print("   - Ensure port 5000 is available")
        
        # Show more detailed error for debugging
        import traceback
        logger.error(f"Detailed error traceback: {traceback.format_exc()}")
        print("\n🔍 Detailed error:")
        traceback.print_exc()

if __name__ == "__main__":
    main()