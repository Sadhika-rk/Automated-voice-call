"""
Integration Service - Handles communication with other team members' modules
Member 1: Integration Layer
"""

import httpx
from typing import Dict, Optional, Any
import logging
from tenacity import retry, stop_after_attempt, wait_exponential

from app.config.settings import settings
from app.utils.exceptions import IntegrationException

logger = logging.getLogger(__name__)


class IntegrationService:
    """
    Service for integrating with other team members' modules
    """
    
    def __init__(self):
        self.timeout = httpx.Timeout(30.0, connect=10.0)
        
        # API endpoints
        self.speech_nlp_url = settings.SPEECH_NLP_API_URL
        self.speech_nlp_key = settings.SPEECH_NLP_API_KEY
        
        self.knowledge_base_url = settings.KNOWLEDGE_BASE_API_URL
        self.knowledge_base_key = settings.KNOWLEDGE_BASE_API_KEY
        
        self.database_url = settings.DATABASE_API_URL
        self.database_key = settings.DATABASE_API_KEY
    
    def _get_headers(self, api_key: str) -> Dict[str, str]:
        """Get common headers for API requests"""
        return {
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json"
        }
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def recognize_speech(
        self, 
        audio_url: str, 
        call_id: str,
        context: str,
        expected_intent: Optional[str] = None
    ) -> Dict:
        """
        Call Member 2's Speech Recognition & NLP API
        
        Args:
            audio_url: URL to audio recording
            call_id: Call identifier
            context: 'admission' or 'alumni'
            expected_intent: Optional hint for expected intent
            
        Returns:
            Dict with text, intent, entities, confidence
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                payload = {
                    "audio_url": audio_url,
                    "call_id": call_id,
                    "context": context,
                    "language": settings.TTS_LANGUAGE
                }
                
                if expected_intent:
                    payload["expected_intent"] = expected_intent
                
                logger.info(f"Calling Speech Recognition API for call {call_id}")
                
                response = await client.post(
                    f"{self.speech_nlp_url}/speech/recognize",
                    json=payload,
                    headers=self._get_headers(self.speech_nlp_key)
                )
                
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Speech recognition successful: {result.get('data', {}).get('text', '')}")
                    return result.get("data", {})
                else:
                    logger.error(f"Speech recognition failed: {response.status_code} - {response.text}")
                    raise IntegrationException(f"Speech recognition API error: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Speech recognition API timeout")
            raise IntegrationException("Speech recognition service timeout")
        except httpx.RequestError as e:
            logger.error(f"Speech recognition API request error: {str(e)}")
            raise IntegrationException(f"Speech recognition service error: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in speech recognition: {str(e)}")
            raise IntegrationException(f"Speech recognition failed: {str(e)}")
    
    async def recognize_speech_mock(
        self, 
        audio_url: str, 
        call_id: str,
        context: str
    ) -> Dict:
        """
        Mock speech recognition for development/testing
        Returns sample data when Member 2's service is not available
        """
        logger.warning("Using MOCK speech recognition service")
        
        # Return mock data
        return {
            "text": "My entrance rank is 2500",
            "confidence": 0.95,
            "intent": "provide_rank",
            "entities": {
                "entrance_rank": 2500
            },
            "sentiment": "neutral",
            "is_question": False
        }
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def answer_question(
        self,
        question: str,
        category: str,
        context: Optional[Dict] = None
    ) -> Dict:
        """
        Call Member 3's Knowledge Base & QA API
        
        Args:
            question: User's question
            category: 'admission' or 'alumni'
            context: Additional context (course, etc.)
            
        Returns:
            Dict with answer, confidence, sources
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                payload = {
                    "question": question,
                    "category": category,
                    "context": context or {}
                }
                
                logger.info(f"Calling Knowledge Base API for question: {question}")
                
                response = await client.post(
                    f"{self.knowledge_base_url}/qa/answer",
                    json=payload,
                    headers=self._get_headers(self.knowledge_base_key)
                )
                
                if response.status_code == 200:
                    result = response.json()
                    logger.info(f"Question answered successfully")
                    return result.get("data", {})
                else:
                    logger.error(f"QA API failed: {response.status_code} - {response.text}")
                    raise IntegrationException(f"QA API error: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Knowledge Base API timeout")
            raise IntegrationException("Knowledge Base service timeout")
        except httpx.RequestError as e:
            logger.error(f"Knowledge Base API request error: {str(e)}")
            raise IntegrationException(f"Knowledge Base service error: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error in question answering: {str(e)}")
            raise IntegrationException(f"Question answering failed: {str(e)}")
    
    async def answer_question_mock(self, question: str, category: str) -> Dict:
        """
        Mock question answering for development/testing
        """
        logger.warning("Using MOCK question answering service")
        
        # Simple mock responses based on keywords
        question_lower = question.lower()
        
        if "fee" in question_lower or "cost" in question_lower:
            return {
                "answer": "The total fee for the B.Tech Computer Science program is 4 lakh 50 thousand rupees per year. This includes tuition fees and other charges.",
                "confidence": 0.95,
                "sources": [{"document": "fee_structure_2024.pdf", "page": 3}]
            }
        elif "scholarship" in question_lower:
            return {
                "answer": "Yes, we offer merit-based scholarships for students who secure a rank under 1000. The scholarship covers up to 50 percent of the tuition fee.",
                "confidence": 0.92,
                "sources": [{"document": "scholarships.pdf", "page": 1}]
            }
        elif "hostel" in question_lower or "accommodation" in question_lower:
            return {
                "answer": "Yes, hostel facilities are available for both boys and girls. The hostel fee is 1 lakh rupees per year including food.",
                "confidence": 0.90,
                "sources": [{"document": "facilities.pdf", "page": 5}]
            }
        elif "placement" in question_lower:
            return {
                "answer": "Our placement record is excellent with an average package of 6 LPA. Top companies like TCS, Infosys, and Wipro recruit from our campus.",
                "confidence": 0.93,
                "sources": [{"document": "placements_2024.pdf", "page": 2}]
            }
        else:
            return {
                "answer": f"Thank you for your question about {question}. For detailed information, please visit our website or contact our admissions office.",
                "confidence": 0.70,
                "sources": []
            }
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def check_eligibility(
        self,
        rank: int,
        marks: float,
        category: str,
        preferred_course: str
    ) -> Dict:
        """
        Check eligibility using Member 3's API
        
        Args:
            rank: Entrance examination rank
            marks: 12th standard marks
            category: Student category (General/OBC/SC/ST)
            preferred_course: Preferred course
            
        Returns:
            Dict with eligibility status
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                payload = {
                    "rank": rank,
                    "marks_12th": marks,
                    "category": category,
                    "preferred_course": preferred_course
                }
                
                logger.info(f"Checking eligibility for rank {rank}, course {preferred_course}")
                
                response = await client.post(
                    f"{self.knowledge_base_url}/qa/eligibility",
                    json=payload,
                    headers=self._get_headers(self.knowledge_base_key)
                )
                
                if response.status_code == 200:
                    result = response.json()
                    return result.get("data", {})
                else:
                    raise IntegrationException(f"Eligibility check failed: {response.status_code}")
                    
        except Exception as e:
            logger.error(f"Eligibility check error: {str(e)}")
            raise IntegrationException(f"Eligibility check failed: {str(e)}")
    
    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=2, max=10))
    async def store_call_data(
        self,
        call_id: str,
        phone_number: str,
        category: str,
        status: str,
        transcript: str,
        collected_data: Dict,
        started_at: str,
        ended_at: str,
        duration: int,
        recording_url: Optional[str] = None
    ) -> Dict:
        """
        Store call data using Member 4's Database API
        
        Args:
            call_id: Call identifier
            phone_number: Recipient phone number
            category: 'admission' or 'alumni'
            status: Call status
            transcript: Full conversation transcript
            collected_data: Data collected during conversation
            started_at: Start timestamp
            ended_at: End timestamp
            duration: Call duration in seconds
            recording_url: Optional recording URL
            
        Returns:
            Dict with storage confirmation
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                payload = {
                    "call_id": call_id,
                    "phone_number": phone_number,
                    "category": category,
                    "status": status,
                    "started_at": started_at,
                    "ended_at": ended_at,
                    "duration": duration,
                    "transcript": transcript,
                    "recording_url": recording_url,
                    "collected_data": collected_data
                }
                
                logger.info(f"Storing call data for {call_id}")
                
                response = await client.post(
                    f"{self.database_url}/calls/store",
                    json=payload,
                    headers=self._get_headers(self.database_key)
                )
                
                if response.status_code in [200, 201]:
                    result = response.json()
                    logger.info(f"Call data stored successfully for {call_id}")
                    return result.get("data", {})
                else:
                    logger.error(f"Failed to store call data: {response.status_code}")
                    raise IntegrationException(f"Database API error: {response.status_code}")
                    
        except httpx.TimeoutException:
            logger.error("Database API timeout")
            raise IntegrationException("Database service timeout")
        except httpx.RequestError as e:
            logger.error(f"Database API request error: {str(e)}")
            raise IntegrationException(f"Database service error: {str(e)}")
        except Exception as e:
            logger.error(f"Unexpected error storing call data: {str(e)}")
            raise IntegrationException(f"Failed to store call data: {str(e)}")
    
    async def store_call_data_mock(self, call_id: str, **kwargs) -> Dict:
        """
        Mock database storage for development/testing
        """
        logger.warning(f"Using MOCK database storage for call {call_id}")
        return {
            "call_id": call_id,
            "stored_at": "2026-12-14T10:35:00Z",
            "success": True
        }
    
    async def update_call_status(
        self,
        call_id: str,
        status: str,
        notes: Optional[str] = None
    ) -> bool:
        """
        Update call status using Member 4's API
        
        Args:
            call_id: Call identifier
            status: New status
            notes: Optional notes
            
        Returns:
            bool: Success status
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                payload = {
                    "status": status
                }
                
                if notes:
                    payload["notes"] = notes
                
                response = await client.patch(
                    f"{self.database_url}/calls/{call_id}/status",
                    json=payload,
                    headers=self._get_headers(self.database_key)
                )
                
                return response.status_code in [200, 204]
                
        except Exception as e:
            logger.error(f"Failed to update call status: {str(e)}")
            return False


# Global instance
integration_service = IntegrationService()
