"""
Knowledge Base & QA Service — Member 3
Entry point for the FastAPI application.

Runs on http://localhost:8002  (port configurable via PORT env var)
"""

import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.config.settings import settings
from app.models.schemas import HealthData, StandardResponse
from app.routes import qa_routes
from app.services.knowledge_base_service import knowledge_base_service
from app.services.vector_store import vector_store_manager
from app.utils.logger import setup_logging

# Configure logging before anything else
setup_logging()
logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Lifespan — startup / shutdown
# ---------------------------------------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Load knowledge data and build FAISS indexes on startup."""
    logger.info("=" * 60)
    logger.info(f"Starting {settings.APP_NAME} v{settings.APP_VERSION}")
    logger.info(f"Environment : {settings.ENVIRONMENT}")
    logger.info(f"Port        : {settings.PORT}")
    logger.info("=" * 60)

    # Load structured JSON knowledge
    knowledge_base_service.load_data()

    # Initialise FAISS vector store (loads or builds indexes)
    vector_store_manager.initialize()

    logger.info("Knowledge base ready.")
    yield

    logger.info("Shutting down Knowledge Base service.")


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description=(
        "Admission and Alumni Knowledge Base with semantic search and QA. "
        "Member 3 module — exposes /api/v1/qa/* endpoints."
    ),
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS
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
# Root / health endpoints
# ---------------------------------------------------------------------------

@app.get("/", response_model=StandardResponse)
async def root():
    return StandardResponse(
        success=True,
        message=f"{settings.APP_NAME} is running",
        data={"version": settings.APP_VERSION, "environment": settings.ENVIRONMENT},
    )


@app.get("/health", response_model=StandardResponse)
async def health_check():
    """Health check — reports vector store status and document counts."""
    adm_docs = vector_store_manager.get_all_documents("admission")
    alm_docs = vector_store_manager.get_all_documents("alumni")

    health = HealthData(
        status="healthy",
        service="knowledge-base",
        version=settings.APP_VERSION,
        vector_store="available" if adm_docs or alm_docs else "empty",
        documents_loaded={
            "admission": len(adm_docs),
            "alumni": len(alm_docs),
        },
    )
    return StandardResponse(
        success=True,
        data=health.model_dump(),
        message="Service is healthy",
    )


# ---------------------------------------------------------------------------
# Include routers
# ---------------------------------------------------------------------------

app.include_router(qa_routes.router, prefix="/api/v1/qa", tags=["QA"])


# ---------------------------------------------------------------------------
# Dev entry point
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=settings.DEBUG,
        log_level=settings.LOG_LEVEL.lower(),
    )
