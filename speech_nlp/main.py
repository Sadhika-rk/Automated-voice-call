"""
Main FastAPI application entry point.
Member 2: Speech Recognition & NLP Module

Runs on port 8001 (configured via settings.PORT).
Member 1 connects to this service at http://localhost:8001/api/v1
"""

import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config.settings import settings
from app.routes.speech_routes import router as speech_router
from app.utils.logger import setup_logging

# Configure logging before anything else
setup_logging()
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Lifespan — pre-load models at startup so the first request is not slow
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Pre-load heavy ML models during startup."""
    logger.info("🚀 Starting Speech Recognition & NLP Service")
    logger.info(f"Environment : {settings.ENVIRONMENT}")
    logger.info(f"Whisper model : {settings.WHISPER_MODEL} ({settings.WHISPER_DEVICE})")
    logger.info(f"spaCy model   : {settings.SPACY_MODEL}")

    # Pre-load Whisper
    try:
        from app.services.stt_service import _load_whisper
        _load_whisper()
    except Exception as exc:
        logger.warning(f"Could not pre-load Whisper at startup: {exc}")

    # Pre-load spaCy
    try:
        from app.services.nlp_service import _load_spacy
        _load_spacy()
    except Exception as exc:
        logger.warning(f"Could not pre-load spaCy at startup: {exc}")

    logger.info("✅ Models loaded — service is ready")
    yield

    logger.info("👋 Shutting down Speech Recognition & NLP Service")


# ---------------------------------------------------------------------------
# FastAPI application
# ---------------------------------------------------------------------------

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Speech Recognition & NLP Service for the Automated Voice Call System.\n\n"
        "Provides:\n"
        "- Speech-to-Text via OpenAI Whisper\n"
        "- Intent classification (rule-based, domain-specific)\n"
        "- Named entity extraction using spaCy\n"
        "- Sentiment analysis\n"
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------------------------------------------------------------------------
# Global exception handler
# ---------------------------------------------------------------------------

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An internal error occurred. Please try again later.",
            },
        },
    )


# ---------------------------------------------------------------------------
# Root / Health
# ---------------------------------------------------------------------------

@app.get("/")
async def root():
    return {
        "success": True,
        "message": "Speech Recognition & NLP Service is running",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT,
    }


@app.get("/health")
async def health():
    from app.services.stt_service import is_stt_ready
    from app.services.nlp_service import is_nlp_ready

    stt_ok = is_stt_ready()
    nlp_ok = is_nlp_ready()
    return {
        "success": True,
        "status": "healthy" if (stt_ok and nlp_ok) else "degraded",
        "service": "speech-nlp-engine",
        "stt_ready": stt_ok,
        "nlp_ready": nlp_ok,
    }


# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------

app.include_router(speech_router, prefix="/api/v1", tags=["Speech & NLP"])


# ---------------------------------------------------------------------------
# Dev entrypoint
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info",
    )
