import os
from dotenv import load_dotenv

# Load configuration from the .env file in the same directory
load_dotenv()

class Config:
    """Flask application configuration class."""
    SECRET_KEY = os.getenv('FLASK_SECRET_KEY', 'default_secret_key_123_abc')
    
    # Database configuration
    DB_HOST = os.getenv('DB_HOST', '127.0.0.1')
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'leadstracker')
    DB_PORT = int(os.getenv('DB_PORT', 3306))
    
    # App-specific configs
    DEBUG = os.getenv('FLASK_DEBUG', 'False').lower() in ('true', '1', 't')
