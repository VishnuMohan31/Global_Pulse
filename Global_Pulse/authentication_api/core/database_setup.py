#!/usr/bin/env python3
"""
Simple MySQL Database Setup for Authentication API
Creates database and tables if they don't exist
"""

import os
import logging
from datetime import datetime
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Setup logging
def setup_logging():
    """Setup centralized logging for all modules"""
    if not os.path.exists('logs'):
        os.makedirs('logs')
    
    # Create logger
    logger = logging.getLogger('auth_api')
    logger.setLevel(logging.DEBUG)
    
    # Create file handler
    log_filename = f"logs/auth_api_{datetime.now().strftime('%Y%m%d')}.log"
    file_handler = logging.FileHandler(log_filename)
    file_handler.setLevel(logging.DEBUG)
    
    # Create console handler
    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    
    # Create formatter
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)
    
    # Add handlers to logger
    if not logger.handlers:
        logger.addHandler(file_handler)
        logger.addHandler(console_handler)
    
    return logger

# Initialize logger
logger = setup_logging()

def create_mysql_database():
    """Create MySQL database if it doesn't exist"""
    logger.info("Starting MySQL database setup process")
    
    try:
        import mysql.connector
        from mysql.connector import errorcode
        logger.debug("MySQL connector imported successfully")
    except ImportError as e:
        logger.error(f"MySQL connector import failed: {e}")
        print("❌ mysql-connector-python not installed")
        print("💡 Install with: pip install mysql-connector-python")
        return False
    
    # Get configuration from .env
    DB_HOST = os.environ.get('DB_HOST', 'localhost')
    DB_USER = os.environ.get('DB_USER', 'root')
    DB_PASSWORD = os.environ.get('DB_PASSWORD', '')
    DB_NAME = os.environ.get('DB_NAME', 'news_auth_db')
    
    logger.info(f"Database configuration - Host: {DB_HOST}, User: {DB_USER}, Database: {DB_NAME}")
    
    try:
        logger.debug("Attempting to connect to MySQL server")
        # Connect to MySQL server
        connection = mysql.connector.connect(
            host=DB_HOST,
            user=DB_USER,
            password=DB_PASSWORD,
            charset='utf8mb4',
            collation='utf8mb4_unicode_ci'
        )
        cursor = connection.cursor()
        logger.info("Successfully connected to MySQL server")
        
        # Create database if it doesn't exist
        logger.debug(f"Creating database '{DB_NAME}' if it doesn't exist")
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{DB_NAME}` CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
        cursor.execute(f"USE `{DB_NAME}`")
        logger.info(f"Database '{DB_NAME}' created/selected successfully")
        
        cursor.close()
        connection.close()
        logger.debug("MySQL connection closed")
        
        print(f"✅ MySQL database '{DB_NAME}' is ready")
        logger.info("MySQL database setup completed successfully")
        return True
        
    except mysql.connector.Error as err:
        if err.errno == errorcode.ER_ACCESS_DENIED_ERROR:
            logger.error("MySQL access denied - invalid credentials")
            print("❌ Access denied. Check MySQL username and password in .env")
        else:
            logger.error(f"MySQL error: {err}")
            print(f"❌ MySQL error: {err}")
        
        print("💡 Make sure MySQL server is running: net start mysql80")
        return False
    
    except Exception as e:
        logger.error(f"Unexpected database setup error: {e}")
        print(f"❌ Database setup error: {e}")
        return False