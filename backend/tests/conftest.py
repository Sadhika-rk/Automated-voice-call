"""
Pytest configuration and fixtures
"""

import pytest
import sys
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent.parent
sys.path.insert(0, str(backend_path))


@pytest.fixture
def test_call_id():
    """Fixture for test call ID"""
    return "test_call_123abc"


@pytest.fixture
def test_phone_number():
    """Fixture for test phone number"""
    return "+919876543210"


@pytest.fixture
def test_admission_data():
    """Fixture for test admission data"""
    return {
        "name": "John Doe",
        "entrance_rank": 2500,
        "marks_12th": 85.5,
        "preferred_course": "Computer Science"
    }


@pytest.fixture
def test_alumni_data():
    """Fixture for test alumni data"""
    return {
        "name": "Jane Smith",
        "employment_status": "employed",
        "organization": "ABC Technologies",
        "higher_studies": False
    }
