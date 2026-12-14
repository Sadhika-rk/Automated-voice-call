"""
Voice Service - Handles Twilio voice calling operations
Member 1: Voice Calling Engine
"""

from twilio.rest import Client
from twilio.twiml.voice_response import VoiceResponse, Gather
from typing import Dict, Optional
import logging
from datetime import datetime
import phonenumbers

from app.config.settings import settings
from app.utils.exceptions import VoiceServiceException

logger = logging.getLogger(__name__)


class VoiceService:
    """
    Service for managing voice calls via Twilio
    """
    
    def __init__(self):
        """Initialize Twilio client"""
        try:
            self.client = Client(
                settings.TWILIO_ACCOUNT_SID,
                settings.TWILIO_AUTH_TOKEN
            )
            self.from_number = settings.TWILIO_PHONE_NUMBER
            self.webhook_base_url = settings.TWILIO_WEBHOOK_BASE_URL
            logger.info("Twilio client initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Twilio client: {str(e)}")
            raise VoiceServiceException(f"Twilio initialization failed: {str(e)}")
    
    def validate_phone_number(self, phone_number: str) -> tuple[bool, str]:
        """
        Validate phone number format
        
        Args:
            phone_number: Phone number to validate
            
        Returns:
            tuple: (is_valid, formatted_number or error_message)
        """
        try:
            parsed = phonenumbers.parse(phone_number, "IN")
            
            if not phonenumbers.is_valid_number(parsed):
                return False, "Invalid phone number"
            
            formatted = phonenumbers.format_number(
                parsed, 
                phonenumbers.PhoneNumberFormat.E164
            )
            return True, formatted
            
        except phonenumbers.NumberParseException as e:
            return False, f"Phone number parse error: {str(e)}"
        except Exception as e:
            return False, f"Validation error: {str(e)}"
    
    async def initiate_call(
        self, 
        phone_number: str, 
        category: str,
        call_id: str,
        metadata: Optional[Dict] = None
    ) -> Dict:
        """
        Initiate an outbound call
        
        Args:
            phone_number: Recipient phone number
            category: 'admission' or 'alumni'
            call_id: Unique call identifier
            metadata: Additional call metadata
            
        Returns:
            Dict with call information
        """
        try:
            # Validate phone number
            is_valid, result = self.validate_phone_number(phone_number)
            if not is_valid:
                raise VoiceServiceException(f"Invalid phone number: {result}")
            
            formatted_number = result
            
            # Construct webhook URL with call_id and category
            status_callback_url = f"{self.webhook_base_url}/api/v1/webhooks/voice/status"
            voice_url = f"{self.webhook_base_url}/api/v1/webhooks/voice/handle?call_id={call_id}&category={category}"
            
            logger.info(f"Initiating call to {formatted_number} (category: {category})")
            
            # Initiate call via Twilio
            call = self.client.calls.create(
                to=formatted_number,
                from_=self.from_number,
                url=voice_url,
                status_callback=status_callback_url,
                status_callback_event=['initiated', 'ringing', 'answered', 'completed'],
                status_callback_method='POST',
                timeout=settings.CALL_TIMEOUT,
                record=settings.RECORDING_ENABLED
            )
            
            logger.info(f"Call initiated successfully. Twilio SID: {call.sid}")
            
            return {
                "call_id": call_id,
                "twilio_sid": call.sid,
                "status": "initiated",
                "phone_number": formatted_number,
                "category": category,
                "initiated_at": datetime.utcnow().isoformat()
            }
            
        except VoiceServiceException as e:
            logger.error(f"Voice service error: {str(e)}")
            raise
        except Exception as e:
            logger.error(f"Failed to initiate call: {str(e)}", exc_info=True)
            raise VoiceServiceException(f"Call initiation failed: {str(e)}")
    
    def generate_twiml_greeting(self, category: str, call_id: str) -> str:
        """
        Generate TwiML for initial greeting
        
        Args:
            category: 'admission' or 'alumni'
            call_id: Unique call identifier
            
        Returns:
            TwiML XML string
        """
        response = VoiceResponse()
        
        # Greeting message based on category
        if category == "admission":
            greeting = (
                f"Hello! This is a call from {settings.COLLEGE_NAME} "
                "regarding your admission enquiry. "
                "May I proceed to ask you a few questions?"
            )
        elif category == "alumni":
            greeting = (
                f"Hello! This is a call from {settings.COLLEGE_NAME}. "
                "We are updating our alumni records. "
                "May I ask you a few questions about your current status?"
            )
        else:
            greeting = f"Hello! This is a call from {settings.COLLEGE_NAME}."
        
        # Speak greeting
        response.say(greeting, voice=settings.TTS_VOICE, language=settings.TTS_LANGUAGE)
        
        # Gather response (yes/no)
        gather = Gather(
            num_digits=1,
            action=f"{self.webhook_base_url}/api/v1/webhooks/voice/process?call_id={call_id}&stage=consent",
            method='POST',
            timeout=10
        )
        gather.say(
            "Press 1 to continue or hang up if you're not interested.",
            voice=settings.TTS_VOICE,
            language=settings.TTS_LANGUAGE
        )
        response.append(gather)
        
        # If no input, repeat
        response.say(
            "We didn't receive any input. Thank you for your time. Goodbye.",
            voice=settings.TTS_VOICE,
            language=settings.TTS_LANGUAGE
        )
        response.hangup()
        
        return str(response)
    
    def generate_twiml_question(
        self, 
        question_text: str, 
        call_id: str,
        stage: str,
        timeout: int = 10
    ) -> str:
        """
        Generate TwiML for asking a question and recording response
        
        Args:
            question_text: Question to ask
            call_id: Call identifier
            stage: Current conversation stage
            timeout: Seconds to wait for response
            
        Returns:
            TwiML XML string
        """
        response = VoiceResponse()
        
        # Ask the question
        response.say(
            question_text,
            voice=settings.TTS_VOICE,
            language=settings.TTS_LANGUAGE
        )
        
        # Record the answer
        response.record(
            action=f"{self.webhook_base_url}/api/v1/webhooks/voice/process?call_id={call_id}&stage={stage}",
            method='POST',
            max_length=30,  # 30 seconds max per response
            play_beep=False,
            timeout=timeout,
            transcribe=False  # We'll use Member 2's service
        )
        
        return str(response)
    
    def generate_twiml_speak(self, text: str) -> str:
        """
        Generate TwiML for speaking text (for answering questions)
        
        Args:
            text: Text to speak
            
        Returns:
            TwiML XML string
        """
        response = VoiceResponse()
        response.say(
            text,
            voice=settings.TTS_VOICE,
            language=settings.TTS_LANGUAGE
        )
        return str(response)
    
    def generate_twiml_completion(self, category: str) -> str:
        """
        Generate TwiML for call completion
        
        Args:
            category: Call category
            
        Returns:
            TwiML XML string
        """
        response = VoiceResponse()
        
        if category == "admission":
            message = (
                "Thank you for providing your information. "
                f"Our admissions team at {settings.COLLEGE_NAME} will contact you soon. "
                "Have a great day!"
            )
        else:
            message = (
                "Thank you for updating your information. "
                f"We appreciate your time. Have a great day!"
            )
        
        response.say(
            message,
            voice=settings.TTS_VOICE,
            language=settings.TTS_LANGUAGE
        )
        response.hangup()
        
        return str(response)
    
    async def get_call_status(self, twilio_sid: str) -> Dict:
        """
        Get current status of a call from Twilio
        
        Args:
            twilio_sid: Twilio call SID
            
        Returns:
            Dict with call status information
        """
        try:
            call = self.client.calls(twilio_sid).fetch()
            
            return {
                "twilio_sid": call.sid,
                "status": call.status,
                "duration": call.duration,
                "direction": call.direction,
                "from_number": call.from_,
                "to_number": call.to
            }
        except Exception as e:
            logger.error(f"Failed to fetch call status: {str(e)}")
            raise VoiceServiceException(f"Status fetch failed: {str(e)}")
    
    async def end_call(self, twilio_sid: str) -> bool:
        """
        End an ongoing call
        
        Args:
            twilio_sid: Twilio call SID
            
        Returns:
            bool: True if successfully ended
        """
        try:
            call = self.client.calls(twilio_sid).update(status='completed')
            logger.info(f"Call {twilio_sid} ended successfully")
            return True
        except Exception as e:
            logger.error(f"Failed to end call: {str(e)}")
            return False
    
    def get_recording_url(self, recording_sid: str) -> str:
        """
        Get URL for call recording
        
        Args:
            recording_sid: Twilio recording SID
            
        Returns:
            Recording URL
        """
        return f"https://api.twilio.com/2010-04-01/Accounts/{settings.TWILIO_ACCOUNT_SID}/Recordings/{recording_sid}"


# Global instance
voice_service = VoiceService()
