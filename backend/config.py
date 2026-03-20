"""
Civic Eye - Configuration Module
================================
Contains all application configuration settings.
"""

import os
from datetime import timedelta

# Base directory of the application
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class Config:
    """Main configuration class for the Flask application."""
    
    # Secret key for session management and JWT tokens
    SECRET_KEY = os.environ.get('SECRET_KEY', 'civic-eye-hackathon-secret-2024')
    
    # JWT Configuration
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'civic-eye-jwt-secret-key-2024-hackathon-32bytes!')  # Must be at least 32 bytes for HS256
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=24)
    
    # Database Configuration (SQLite for hackathon simplicity)
    SQLALCHEMY_DATABASE_URI = f'sqlite:///{os.path.join(BASE_DIR, "database.db")}'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # File Upload Configuration
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'uploads')
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB max file size
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'pdf', 'doc', 'docx'}
    
    # Email Configuration (Mock for hackathon)
    MAIL_ENABLED = True  # Set to False to disable email logging
    MAIL_LOG_FILE = os.path.join(BASE_DIR, 'email_log.txt')


# Ensure upload folder exists
os.makedirs(Config.UPLOAD_FOLDER, exist_ok=True)
