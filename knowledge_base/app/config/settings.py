"""
Configuration settings for the Knowledge Base service (Member 3)
Loads from environment variables / .env file
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """Knowledge Base service settings"""

    # Application
    APP_NAME: str = "Knowledge Base & QA Service"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8002

    # Security
    API_KEY: str = "member3-api-key"
    SECRET_KEY: str = "kb-secret-key-change-in-production"

    # Paths (resolved relative to the package root at runtime)
    DATA_DIR: str = ""          # filled in settings.py init below
    VECTOR_STORE_DIR: str = ""  # filled in settings.py init below

    # Vector search
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"   # sentence-transformers model
    VECTOR_DIMENSION: int = 384
    TOP_K_RESULTS: int = 5
    SIMILARITY_THRESHOLD: float = 0.35           # cosine-similarity cutoff (0-1)

    # QA
    MIN_CONFIDENCE: float = 0.40
    MAX_ANSWER_LENGTH: int = 500

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/kb.log"

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:8000"]

    class Config:
        env_file = ".env"
        case_sensitive = True


# Create settings instance
settings = Settings()

# Resolve data/vector-store directories relative to this file's location
_BASE_DIR = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if not settings.DATA_DIR:
    settings.DATA_DIR = os.path.join(_BASE_DIR, "data")

if not settings.VECTOR_STORE_DIR:
    settings.VECTOR_STORE_DIR = os.path.join(_BASE_DIR, "vector_store")
