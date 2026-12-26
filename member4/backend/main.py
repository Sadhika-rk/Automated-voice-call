"""
main.py
-------
FastAPI application entry point for Member 4 — Database & Response Management.
Port: 8003

Start with:
    uvicorn main:app --reload --port 8003
"""
from datetime import datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routes import calls, responses, dashboard, auth

app = FastAPI(
    title       = "Voice Call System — Database & Response Management",
    description = "Member 4: Stores call data, manages responses, and powers the admin dashboard.",
    version     = "1.0.0",
    docs_url    = "/docs",   # Swagger UI  → http://localhost:8003/docs
    redoc_url   = "/redoc",  # ReDoc UI    → http://localhost:8003/redoc
)

# CORS: allow the React dashboard (port 3000) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins   = ["http://localhost:3000", "http://localhost:8000"],
    allow_credentials = True,
    allow_methods   = ["*"],
    allow_headers   = ["*"],
)

# Register route files
app.include_router(calls.router)
app.include_router(responses.router)
app.include_router(dashboard.router)
app.include_router(auth.router)


@app.get("/health", tags=["Health"], summary="Check if the server is running")
async def health_check():
    return {
        "status":    "ok",
        "module":    "Member 4 — Database & Response Management",
        "timestamp": datetime.utcnow().isoformat(),
    }


@app.get("/", tags=["Root"])
async def root():
    return {
        "message": "Member 4 API is running",
        "docs":    "http://localhost:8003/docs",
    }
