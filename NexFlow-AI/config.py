import os
from datetime import timedelta

# Application Configuration
class Config:
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY')

    # JWT Configuration
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=30)

    # MongoDB Configuration
    MONGODB_URI = os.environ.get('MONGODB_URI')
    MONGODB_DB = os.environ.get('MONGODB_DB', 'nexflow_ai')

    # Initialize MongoDB
    def init_app(self, app):
        from backend.app import mongo
        mongo.init_app(app)

    # AI API Configuration - Google AI Studio (Gemini)
    AI_PROVIDER = os.environ.get('AI_PROVIDER', 'google_genai')
    AI_API_KEY = os.environ.get('AI_API_KEY')
    AI_MODEL = os.environ.get('AI_MODEL', 'gemini-1.5-flash')
    AI_BASE_URL = os.environ.get('AI_BASE_URL', 'https://generativelanguage.googleapis.com/v1beta')

    # Security
    # HttpOnly cookie settings for production
    JWT_TOKEN_LOCATION = ['headers', 'cookies']
    JWT_COOKIE_CSRF_PROTECT = True
    JWT_COOKIE_SECURE = os.environ.get('JWT_COOKIE_SECURE', 'False').lower() == 'true'
    JWT_COOKIE_SAME_SITE = 'Lax'

    # Application settings
    DEBUG = os.environ.get('FLASK_DEBUG', 'False').lower() == 'true'
    PORT = int(os.environ.get('PORT', '5000'))

    # Enforce production security
    def validate_required_envVars(self):
        """Validate that required environment variables are set."""
        required = ['SECRET_KEY', 'MONGODB_URI', 'JWT_SECRET_KEY']
        missing = [v for v in required if not getattr(self, v, None)]
        if missing:
            raise ValueError(f'Missing required environment variables: {missing}')


# Default environment variables for .env file (not committed to git)
def get_env_vars():
    """Return environment variable configuration for .env file"""
    return {
        'SECRET_KEY': 'change-this-to-a-secure-random-value',
        'JWT_SECRET_KEY': 'change-this-to-a-secure-jwt-secret',
        'MONGODB_URI': 'mongodb+srv://username:password@cluster0.mongodb.net/nexflow_ai',
        'MONGODB_DB': 'nexflow_ai',
        'AI_PROVIDER': 'google_genai',
        'AI_API_KEY': 'your-google-ai-studio-key-here',
        'AI_MODEL': 'gemini-1.5-flash',
        'AI_BASE_URL': 'https://generativelanguage.googleapis.com/v1beta',
        'FLASK_DEBUG': 'False',
        'FLASK_PORT': '5000',
        'JWT_COOKIE_SECURE': 'True',
        'PORT': '10000',
    }