# config.py
# Centralized configuration for the application

import os
from pathlib import Path
from typing import Set

# -------------------------------------------------
# Base
# -------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent
ENV = os.getenv("APP_ENV", "development")

# -------------------------------------------------
# Application Settings
# -------------------------------------------------
DEBUG: bool = os.getenv("DEBUG", "false").lower() == "true"

SECRET_KEY: str = os.getenv(
    "SECRET_KEY",
    "unsafe-dev-key-change-me",
)

APP_HOST: str = os.getenv("APP_HOST", "0.0.0.0")
APP_PORT: int = int(os.getenv("APP_PORT", 8000))

# -------------------------------------------------
# Database
# -------------------------------------------------
DATABASE_URL: str = os.getenv(
    "DATABASE_URL",
    "sqlite:///app.db",
)

DATABASE_HOST: str = os.getenv("DATABASE_HOST", "localhost")
DATABASE_PORT: int = int(os.getenv("DATABASE_PORT", 5432))
DATABASE_NAME: str = os.getenv("DATABASE_NAME", "myapp")
DATABASE_USER: str = os.getenv("DATABASE_USER", "admin")
DATABASE_PASSWORD: str = os.getenv("DATABASE_PASSWORD", "")

# -------------------------------------------------
# API
# -------------------------------------------------
API_VERSION: str = os.getenv("API_VERSION", "v1")
API_BASE_URL: str = os.getenv("API_BASE_URL", "/api")
MAX_REQUEST_SIZE: int = int(
    os.getenv("MAX_REQUEST_SIZE", 16 * 1024 * 1024)
)  # 16MB

# -------------------------------------------------
# Logging
# -------------------------------------------------
LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE: str = os.getenv("LOG_FILE", "app.log")
LOG_FORMAT: str = os.getenv(
    "LOG_FORMAT",
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
)

# -------------------------------------------------
# Cache
# -------------------------------------------------
CACHE_TYPE: str = os.getenv("CACHE_TYPE", "redis")
CACHE_HOST: str = os.getenv("CACHE_HOST", "localhost")
CACHE_PORT: int = int(os.getenv("CACHE_PORT", 6379))
CACHE_TTL: int = int(os.getenv("CACHE_TTL", 3600))  # seconds

# -------------------------------------------------
# Email
# -------------------------------------------------
SMTP_HOST: str = os.getenv("SMTP_HOST", "smtp.gmail.com")
SMTP_PORT: int = int(os.getenv("SMTP_PORT", 587))
SMTP_USERNAME: str = os.getenv("SMTP_USERNAME", "")
SMTP_PASSWORD: str = os.getenv("SMTP_PASSWORD", "")
SMTP_USE_TLS: bool = os.getenv("SMTP_USE_TLS", "true").lower() == "true"

# -------------------------------------------------
# File Uploads
# -------------------------------------------------
UPLOAD_FOLDER: Path = Path(
    os.getenv("UPLOAD_FOLDER", BASE_DIR / "uploads")
)

ALLOWED_EXTENSIONS: Set[str] = {
    "txt", "pdf", "png", "jpg", "jpeg", "gif"
}

MAX_FILE_SIZE: int = int(
    os.getenv("MAX_FILE_SIZE", 5 * 1024 * 1024)
)  # 5MB
