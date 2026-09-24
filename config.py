import os
import urllib.parse
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

BASE_DIR = os.path.abspath(os.path.dirname(__file__))

class Config:
    """Application configuration class."""
    SECRET_KEY = os.getenv('SECRET_KEY', 'child-nutrition-secret-key-review2-2026')
    
    # MySQL Database Settings
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = os.getenv('DB_PORT', '3306')
    DB_NAME = os.getenv('DB_NAME', 'child_nutrition_db')
    
    # URL encode password to handle special characters (@, #, :, etc.) safely
    encoded_password = urllib.parse.quote_plus(DB_PASSWORD) if DB_PASSWORD else ''
    
    # Check for direct database URL or SQLite fallback
    use_sqlite = os.getenv('USE_SQLITE_FALLBACK', 'False').lower() in ('true', '1', 't')
    database_url = os.getenv('DATABASE_URL')

    if database_url:
        SQLALCHEMY_DATABASE_URI = database_url
    elif use_sqlite:
        SQLALCHEMY_DATABASE_URI = f"sqlite:///{os.path.join(BASE_DIR, 'database', 'child_nutrition.db')}"
    else:
        # Standard MySQL connection using PyMySQL
        if encoded_password:
            SQLALCHEMY_DATABASE_URI = (
                f"mysql+pymysql://{DB_USER}:{encoded_password}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
            )
        else:
            SQLALCHEMY_DATABASE_URI = (
                f"mysql+pymysql://{DB_USER}@{DB_HOST}:{DB_PORT}/{DB_NAME}?charset=utf8mb4"
            )

    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_recycle': 280,
        'pool_pre_ping': True
    }
