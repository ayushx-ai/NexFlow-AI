"""Central configuration. Reads the SAME environment variable names that are
already set on Render (SECRET_KEY, JWT_SECRET_KEY, MONGODB_URI, AI_* ...)."""
import os
import secrets
from datetime import timedelta

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:  # python-dotenv is optional in production
    pass


def _bool(name, default=False):
    return os.environ.get(name, str(default)).strip().lower() in ("1", "true", "yes", "on")


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY") or SECRET_KEY

    # MongoDB
    MONGODB_URI = os.environ.get("MONGODB_URI") or os.environ.get("MONGO_URI") or "mongodb://localhost:27017"
    MONGODB_DB = os.environ.get("MONGODB_DB") or os.environ.get("MONGO_DB") or "nexflow_ai"

    # JWT in HttpOnly cookies + CSRF double-submit header
    JWT_TOKEN_LOCATION = ["cookies"]
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=12)
    JWT_COOKIE_SECURE = _bool("JWT_COOKIE_SECURE", False)
    JWT_COOKIE_SAMESITE = "Lax"
    JWT_COOKIE_CSRF_PROTECT = True
    JWT_ACCESS_CSRF_HEADER_NAME = "X-CSRF-TOKEN"
    JWT_ACCESS_COOKIE_PATH = "/"

    # AI layer
    AI_PROVIDER = (os.environ.get("AI_PROVIDER") or "gemini").strip().lower()
    AI_API_KEY = os.environ.get("AI_API_KEY") or ""
    AI_MODEL = os.environ.get("AI_MODEL") or ""
    AI_BASE_URL = os.environ.get("AI_BASE_URL") or ""
    AI_TIMEOUT = int(os.environ.get("AI_TIMEOUT", "30"))

    DEBUG = _bool("FLASK_DEBUG", False)
    RATELIMIT_ENABLED = True
    MAX_CONTENT_LENGTH = 1024 * 1024
    JSON_SORT_KEYS = False
