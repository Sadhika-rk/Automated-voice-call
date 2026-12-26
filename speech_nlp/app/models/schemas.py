"""
Pydantic request/response schemas for the Speech Recognition & NLP service.
Member 2: Speech Recognition & NLP Module

These schemas must match the API contracts defined in docs/api_contracts.md
and the payload shapes expected by Member 1's IntegrationService.
"""

from typing import Any, Dict, List, Optional, Union
from pydantic import BaseModel, Field


# ---------------------------------------------------------------------------
# Shared / common
# ---------------------------------------------------------------------------

class APIResponse(BaseModel):
    """Standard envelope used in every response (mirrors Member 1's format)."""
    success: bool
    data: Optional[Any] = None
    message: Optional[str] = None
    error: Optional[Dict[str, str]] = None


# ---------------------------------------------------------------------------
# 2.1  Speech Recognition  —  POST /api/v1/speech/recognize
# ---------------------------------------------------------------------------

class SpeechRecognizeRequest(BaseModel):
    """
    Request sent by Member 1's IntegrationService.recognize_speech().

    Fields
    ------
    audio_url      : Twilio recording URL (e.g. https://api.twilio.com/recordings/xxx)
    call_id        : Internal call identifier — used for logging / traceability
    context        : "admission" or "alumni" — drives entity extraction hints
    language       : BCP-47 language tag, e.g. "en-IN"
    expected_intent: Optional hint from Member 1 about what intent to look for
    """
    audio_url: str = Field(..., description="URL to the audio recording")
    call_id: str = Field(..., description="Internal call identifier")
    context: str = Field(..., description="'admission' or 'alumni'")
    language: str = Field("en-IN", description="BCP-47 language tag")
    expected_intent: Optional[str] = Field(
        None, description="Optional hint for expected intent"
    )


class EntitiesAdmission(BaseModel):
    """Entities relevant to an admission call."""
    name: Optional[str] = None
    entrance_rank: Optional[int] = None
    marks: Optional[float] = None          # 12th-standard percentage
    course: Optional[str] = None           # preferred course


class EntitiesAlumni(BaseModel):
    """Entities relevant to an alumni call."""
    name: Optional[str] = None
    employment_status: Optional[str] = None   # "employed" / "unemployed" / "self-employed"
    organization: Optional[str] = None
    higher_studies: Optional[Union[bool, str]] = None  # True/False or "yes"/"no"


class SpeechRecognizeData(BaseModel):
    """
    Payload inside the 'data' key of the speech/recognize response.

    Member 1's conversation_service.process_response() reads:
      - text           : raw transcribed string
      - confidence     : STT confidence score 0–1
      - intent         : string label (e.g. "provide_rank")
      - entities       : dict keyed by field names defined in ConversationService
      - sentiment      : "positive" / "neutral" / "negative"
      - is_question    : True  → Member 1 routes to QA flow (Member 3)
                         False → Member 1 stores entity & advances stage
    """
    text: str
    confidence: float
    intent: str
    entities: Dict[str, Any] = Field(default_factory=dict)
    sentiment: str = "neutral"
    is_question: bool = False


# ---------------------------------------------------------------------------
# 2.2  Intent identification  —  POST /api/v1/nlp/intent
# ---------------------------------------------------------------------------

class IntentRequest(BaseModel):
    text: str = Field(..., description="Already-transcribed text")
    context: str = Field("admission", description="'admission' or 'alumni'")


class IntentData(BaseModel):
    intent: str
    confidence: float
    entities: Dict[str, Any] = Field(default_factory=dict)
    is_question: bool
    category: str


# ---------------------------------------------------------------------------
# 2.3  Entity extraction  —  POST /api/v1/nlp/entities
# ---------------------------------------------------------------------------

class EntityRequest(BaseModel):
    text: str = Field(..., description="Text to extract entities from")
    entity_types: Optional[List[str]] = Field(
        None,
        description="Specific entity types to extract; None means extract all",
    )
    context: Optional[str] = Field(None, description="'admission' or 'alumni'")


class EntityData(BaseModel):
    entities: Dict[str, Any] = Field(default_factory=dict)


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

class HealthData(BaseModel):
    status: str
    service: str
    whisper_model: str
    spacy_model: str
    stt_ready: bool
    nlp_ready: bool
