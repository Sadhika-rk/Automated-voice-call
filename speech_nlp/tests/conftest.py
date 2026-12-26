"""
Shared pytest fixtures for the Speech Recognition & NLP service tests.
"""

import sys
import os

# Allow imports from the speech_nlp/ package root
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import pytest
from fastapi.testclient import TestClient

from main import app
from app.config.settings import settings


@pytest.fixture(scope="module")
def client():
    """Synchronous TestClient for FastAPI route tests."""
    with TestClient(app) as c:
        yield c


@pytest.fixture
def auth_headers():
    """Valid Authorization header."""
    return {"Authorization": f"Bearer {settings.API_KEY}"}


@pytest.fixture
def bad_auth_headers():
    """Invalid Authorization header."""
    return {"Authorization": "Bearer wrong-key"}


# ---------------------------------------------------------------------------
# Sample texts for NLP unit tests
# ---------------------------------------------------------------------------

@pytest.fixture
def admission_rank_text():
    return "My entrance rank is 2500"


@pytest.fixture
def admission_marks_text():
    return "I scored 85.5 percent in my 12th standard"


@pytest.fixture
def admission_course_text():
    return "I am interested in Computer Science"


@pytest.fixture
def admission_name_text():
    return "My name is John Doe"


@pytest.fixture
def alumni_employed_text():
    return "Yes, I am currently working at Infosys"


@pytest.fixture
def alumni_unemployed_text():
    return "No, I am currently not employed"


@pytest.fixture
def alumni_higher_studies_text():
    return "I am pursuing my M.Tech right now"


@pytest.fixture
def question_text():
    return "What is the fee structure for Computer Science?"


@pytest.fixture
def yes_text():
    return "Yes"


@pytest.fixture
def no_text():
    return "No"
