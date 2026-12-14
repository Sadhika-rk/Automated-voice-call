"""
Tests for Voice Service
Member 1: Voice Calling Engine
"""

import pytest
from unittest.mock import Mock, patch, AsyncMock
from app.services.voice_service import VoiceService
from app.utils.exceptions import VoiceServiceException


@pytest.fixture
def voice_service():
    """Fixture for VoiceService"""
    with patch('app.services.voice_service.Client'):
        service = VoiceService()
        return service


def test_validate_phone_number_valid(voice_service):
    """Test phone number validation with valid number"""
    is_valid, result = voice_service.validate_phone_number("+919876543210")
    assert is_valid is True
    assert result.startswith("+91")


def test_validate_phone_number_invalid(voice_service):
    """Test phone number validation with invalid number"""
    is_valid, result = voice_service.validate_phone_number("invalid")
    assert is_valid is False


@pytest.mark.asyncio
async def test_initiate_call_success(voice_service):
    """Test successful call initiation"""
    # Mock Twilio client
    mock_call = Mock()
    mock_call.sid = "CA1234567890"
    voice_service.client.calls.create = Mock(return_value=mock_call)
    
    result = await voice_service.initiate_call(
        phone_number="+919876543210",
        category="admission",
        call_id="test_call_123"
    )
    
    assert result["call_id"] == "test_call_123"
    assert result["twilio_sid"] == "CA1234567890"
    assert result["status"] == "initiated"


@pytest.mark.asyncio
async def test_initiate_call_invalid_phone(voice_service):
    """Test call initiation with invalid phone number"""
    with pytest.raises(VoiceServiceException):
        await voice_service.initiate_call(
            phone_number="invalid",
            category="admission",
            call_id="test_call_123"
        )


def test_generate_twiml_greeting(voice_service):
    """Test TwiML greeting generation"""
    twiml = voice_service.generate_twiml_greeting("admission", "test_call_123")
    
    assert "<Response>" in twiml
    assert "<Say>" in twiml
    assert "</Response>" in twiml


def test_generate_twiml_question(voice_service):
    """Test TwiML question generation"""
    twiml = voice_service.generate_twiml_question(
        question_text="What is your name?",
        call_id="test_call_123",
        stage="collect_name"
    )
    
    assert "<Response>" in twiml
    assert "<Say>" in twiml
    assert "<Record" in twiml


def test_generate_twiml_completion(voice_service):
    """Test TwiML completion generation"""
    twiml = voice_service.generate_twiml_completion("admission")
    
    assert "<Response>" in twiml
    assert "<Say>" in twiml
    assert "<Hangup/>" in twiml
