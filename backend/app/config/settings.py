"""
Configuration settings for the application
Loads from environment variables
"""

from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    """
    Application settings loaded from environment variables
    """
    
    # Application
    APP_NAME: str = "Voice Automation System"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True
    
    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    BACKEND_URL: str = "http://localhost:8000"
    FRONTEND_URL: str = "http://localhost:3000"
    
    # Database
    DATABASE_URL: str = "sqlite:///./voice_automation.db"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-this-in-production"
    JWT_SECRET: str = "your-jwt-secret-change-this"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Twilio Configuration
    TWILIO_ACCOUNT_SID: str = ""
    TWILIO_AUTH_TOKEN: str = ""
    TWILIO_PHONE_NUMBER: str = ""
    TWILIO_WEBHOOK_BASE_URL: str = "https://your-domain.com"
    
    # TTS Configuration
    TTS_PROVIDER: str = "twilio"
    TTS_VOICE: str = "Polly.Joanna"
    TTS_LANGUAGE: str = "en-IN"
    
    # Member APIs
    SPEECH_NLP_API_URL: str = "http://localhost:8001/api/v1"
    SPEECH_NLP_API_KEY: str = "member2-api-key"
    
    KNOWLEDGE_BASE_API_URL: str = "http://localhost:8002/api/v1"
    KNOWLEDGE_BASE_API_KEY: str = "member3-api-key"
    
    DATABASE_API_URL: str = "http://localhost:8003/api/v1"
    DATABASE_API_KEY: str = "member4-api-key"
    
    # Call Configuration
    MAX_CALL_DURATION: int = 600  # seconds
    MAX_RETRY_ATTEMPTS: int = 2
    CALL_TIMEOUT: int = 30
    CONVERSATION_TIMEOUT: int = 120
    
    # Audio Configuration
    AUDIO_ENCODING: str = "audio/wav"
    SAMPLE_RATE: int = 8000
    RECORDING_ENABLED: bool = True
    
    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/app.log"
    
    # Rate Limiting
    RATE_LIMIT_CALLS_PER_HOUR: int = 100
    RATE_LIMIT_CALLS_PER_DAY: int = 500
    
    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_ENABLED: bool = False
    
    # College Information
    COLLEGE_NAME: str = "ABC College"
    COLLEGE_PHONE: str = "+91-XXX-XXX-XXXX"
    COLLEGE_EMAIL: str = "admissions@abccollege.edu"
    COLLEGE_WEBSITE: str = "https://www.abccollege.edu"
    
    # CORS
    CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:3001"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"


# Create settings instance
settings = Settings()
