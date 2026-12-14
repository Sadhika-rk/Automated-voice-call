"""
Voice and TTS related routes
Member 1: Voice Calling Engine
"""

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional
import logging
from datetime import datetime

from app.services.voice_service import voice_service

logger = logging.getLogger(__name__)

router = APIRouter()


class SpeakRequest(BaseModel):
    """Request model for TTS"""
    text: str
    voice: Optional[str] = None
    language: Optional[str] = None


class SpeakResponse(BaseModel):
    """Response model for TTS"""
    success: bool
    twiml: Optional[str] = None
    message: Optional[str] = None
    timestamp: str = datetime.utcnow().isoformat()


@router.post("/voice/speak", response_model=SpeakResponse)
async def generate_speech(request: SpeakRequest):
    """
    Generate TwiML for text-to-speech
    
    - **text**: Text to convert to speech
    - **voice**: Optional voice selection
    - **language**: Optional language code
    
    Returns TwiML XML for playing the speech
    """
    try:
        logger.info(f"Generating speech for text: {request.text[:50]}...")
        
        twiml = voice_service.generate_twiml_speak(request.text)
        
        return SpeakResponse(
            success=True,
            twiml=twiml,
            message="TwiML generated successfully"
        )
        
    except Exception as e:
        logger.error(f"Failed to generate speech: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to generate speech: {str(e)}"
        )


@router.post("/voice/validate-phone")
async def validate_phone_number(phone_number: str):
    """
    Validate a phone number format
    
    - **phone_number**: Phone number to validate
    
    Returns validation result and formatted number
    """
    try:
        is_valid, result = voice_service.validate_phone_number(phone_number)
        
        if is_valid:
            return {
                "success": True,
                "valid": True,
                "formatted_number": result,
                "message": "Phone number is valid"
            }
        else:
            return {
                "success": True,
                "valid": False,
                "error": result,
                "message": "Phone number is invalid"
            }
            
    except Exception as e:
        logger.error(f"Phone validation error: {str(e)}")
        raise HTTPException(
            status_code=500,
            detail=f"Validation failed: {str(e)}"
        )
