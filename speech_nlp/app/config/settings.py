"""
Configuration settings for the Speech Recognition & NLP service
Member 2: Speech Recognition & NLP Module
"""

from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables or .env file.
    """

    # Application
    APP_NAME: str = "Speech Recognition & NLP Service"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8001

    # Security
    API_KEY: str = "member2-api-key"

    # Whisper STT Configuration
    # Model sizes: "tiny", "base", "small", "medium", "large"
    # "base" is a good balance of speed and accuracy for real-time use.
    WHISPER_MODEL: str = "base"
    # Device: "cpu" or "cuda" (GPU if available)
    WHISPER_DEVICE: str = "cpu"
    # Whisper language hint (None = auto-detect, "en" = force English)
    WHISPER_LANGUAGE: str = "en"

    # Audio download settings
    # Twilio recordings need auth when fetching
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    # Timeout in seconds for downloading audio from a URL
    AUDIO_DOWNLOAD_TIMEOUT: int = 30

    # NLP / spaCy
    # spaCy model: "en_core_web_sm" (small), "en_core_web_md" (medium)
    SPACY_MODEL: str = "en_core_web_sm"

    # Confidence thresholds
    STT_CONFIDENCE_THRESHOLD: float = 0.4
    NLP_CONFIDENCE_THRESHOLD: float = 0.5

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/speech_nlp.log"

    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:8000", "http://localhost:3000"]

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
