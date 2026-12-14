"""
Main FastAPI application entry point
Voice Call Automation System - Member 1
"""

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import uvicorn
import logging
from contextlib import asynccontextmanager

from app.config.settings import settings
from app.routes import call_routes, voice_routes, webhook_routes
from app.utils.logger import setup_logging

# Setup logging
setup_logging()
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifecycle events for the application
    """
    # Startup
    logger.info("🚀 Starting Voice Call Automation System")
    logger.info(f"Environment: {settings.ENVIRONMENT}")
    logger.info(f"Debug Mode: {settings.DEBUG}")
    
    yield
    
    # Shutdown
    logger.info("👋 Shutting down Voice Call Automation System")


# Create FastAPI application
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Intelligent Voice Call Automation and Response Management System",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Exception handlers
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    """
    Global exception handler
    """
    logger.error(f"Unhandled exception: {str(exc)}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "error": {
                "code": "INTERNAL_ERROR",
                "message": "An internal error occurred. Please try again later."
            }
        }
    )


# Health check endpoint
@app.get("/")
async def root():
    """
    Root endpoint - health check
    """
    return {
        "success": True,
        "message": "Voice Call Automation System is running",
        "version": settings.APP_VERSION,
        "environment": settings.ENVIRONMENT
    }


@app.get("/health")
async def health_check():
    """
    Health check endpoint
    """
    return {
        "success": True,
        "status": "healthy",
        "service": "voice-calling-engine"
    }


# Include routers
app.include_router(call_routes.router, prefix="/api/v1", tags=["Calls"])
app.include_router(voice_routes.router, prefix="/api/v1", tags=["Voice"])
app.include_router(webhook_routes.router, prefix="/api/v1/webhooks", tags=["Webhooks"])


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level="info"
    )
