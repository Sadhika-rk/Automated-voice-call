"""
Shared pytest fixtures for Knowledge Base service tests.
"""

import pytest
from fastapi.testclient import TestClient

from main import app
from app.config.settings import settings
from app.services.knowledge_base_service import knowledge_base_service
from app.services.vector_store import vector_store_manager


@pytest.fixture(scope="session", autouse=True)
def load_knowledge():
    """Load knowledge data once for the entire test session."""
    knowledge_base_service.load_data()
    vector_store_manager.initialize()


@pytest.fixture(scope="session")
def client():
    """Synchronous test client for the FastAPI app."""
    with TestClient(app) as c:
        yield c


@pytest.fixture
def auth_headers():
    """Authorization headers using the configured API key."""
    return {"Authorization": f"Bearer {settings.API_KEY}"}
