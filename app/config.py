"""
Application Configuration
=========================
Reads settings from environment variables (or a .env file).
Uses pydantic-settings so every value is validated at startup.
"""

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Central configuration — values come from the .env file."""

    APP_NAME: str = "Library Management API"
    DEBUG: bool = False
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/library_db"

    class Config:
        env_file = ".env"


# Single, reusable instance imported everywhere as `from app.config import settings`
settings = Settings()
