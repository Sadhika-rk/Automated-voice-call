"""
Speech Recognition & NLP API routes.
Member 2: Speech Recognition & NLP Module

Endpoints
---------
POST /api/v1/speech/recognize   — STT + full NLP pipeline (called by Member 1)
POST /api/v1/nlp/intent         — Intent classification on pre-transcribed text
POST /api/v1/nlp/entities       — Entity extraction on pre-transcribed text
GET  /health                    — Service health check
"""

import asyncio
import logging
from fastapi import APIRouter, Depends, Header, HTTPException, status

from app.config.settings import settings
from app.models.schemas import (
    APIResponse,
    EntityData,
    EntityRequest,
    HealthData,
    IntentData,
    IntentRequest,
    SpeechRecognizeData,
    SpeechRecognizeRequest,
)
from app.services import nlp_service, stt_service
from app.utils.exceptions import (
    AudioDownloadError,
    NLPProcessingError,
    TranscriptionError,
)

logger = logging.getLogger(__name__)

router = APIRouter()


# ---------------------------------------------------------------------------
# API-key authentication dependency
# ---------------------------------------------------------------------------

async def verify_api_key(authorization: str = Header(...)):
    """
    Validate the Authorization header.
    Expected format: "Bearer <api-key>"
    """
    if not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid Authorization header format. Use 'Bearer <api-key>'",
        )
    token = authorization[len("Bearer "):].strip()
    if token != settings.API_KEY:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid API key",
        )


# ---------------------------------------------------------------------------
# 2.1  Speech-to-Text + NLP Pipeline
# ---------------------------------------------------------------------------

@router.post(
    "/speech/recognize",
    response_model=APIResponse,
    summary="Transcribe audio and run NLP analysis",
    description=(
        "Download an audio recording, transcribe it with Whisper, "
        "then run intent classification and entity extraction with spaCy. "
        "Called by Member 1's IntegrationService on each user response."
    ),
)
async def recognize_speech(
    request: SpeechRecognizeRequest,
    _: None = Depends(verify_api_key),
):
    """
    Main endpoint used by Member 1.

    Returns a JSON object whose ``data`` field matches the shape read by
    ``IntegrationService.recognize_speech()`` in Member 1's backend.
    """
    logger.info(
        f"[{request.call_id}] Speech recognition request "
        f"(context={request.context}, expected_intent={request.expected_intent})"
    )

    # --- Step 1: Speech-to-Text ------------------------------------------------
    try:
        # Run the synchronous Whisper inference in a thread pool to avoid
        # blocking the FastAPI event loop.
        loop = asyncio.get_event_loop()
        text, stt_confidence = await loop.run_in_executor(
            None,
            lambda: _run_stt(request.audio_url, request.language),
        )
    except AudioDownloadError as exc:
        logger.error(f"[{request.call_id}] Audio download failed: {exc}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Could not download audio: {exc}",
        )
    except TranscriptionError as exc:
        logger.error(f"[{request.call_id}] Transcription failed: {exc}")
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=f"Transcription failed: {exc}",
        )

    logger.info(f"[{request.call_id}] Transcription: '{text}' (conf={stt_confidence:.2f})")

    # --- Step 2: NLP -----------------------------------------------------------
    try:
        nlp_result = nlp_service.process_text(
            text=text,
            context=request.context,
            expected_intent=request.expected_intent,
        )
    except NLPProcessingError as exc:
        logger.error(f"[{request.call_id}] NLP failed: {exc}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"NLP processing failed: {exc}",
        )

    # --- Step 3: Compose response ---------------------------------------------
    # Combine STT confidence and NLP confidence (geometric mean)
    combined_confidence = round(
        (stt_confidence * nlp_result["confidence"]) ** 0.5, 4
    )

    data = SpeechRecognizeData(
        text=text,
        confidence=combined_confidence,
        intent=nlp_result["intent"],
        entities=nlp_result["entities"],
        sentiment=nlp_result["sentiment"],
        is_question=nlp_result["is_question"],
    )

    logger.info(
        f"[{request.call_id}] NLP result: intent={data.intent}, "
        f"entities={data.entities}, is_question={data.is_question}"
    )

    return APIResponse(
        success=True,
        data=data.model_dump(),
        message="Speech recognized and analyzed successfully",
    )


def _run_stt(audio_url: str, language: str):
    """Synchronous wrapper called in a thread-pool executor."""
    audio_bytes = stt_service.download_audio(audio_url)
    return stt_service.transcribe_audio(audio_bytes, language=language)


# ---------------------------------------------------------------------------
# 2.2  Intent identification (text already available)
# ---------------------------------------------------------------------------

@router.post(
    "/nlp/intent",
    response_model=APIResponse,
    summary="Identify intent from transcribed text",
    description=(
        "Accepts pre-transcribed text and returns the intent, confidence, "
        "extracted entities, and question flag."
    ),
)
async def identify_intent(
    request: IntentRequest,
    _: None = Depends(verify_api_key),
):
    logger.info(
        f"Intent request: text='{request.text[:60]}…', context={request.context}"
    )

    try:
        result = nlp_service.process_text(
            text=request.text,
            context=request.context,
        )
    except NLPProcessingError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        )

    data = IntentData(
        intent=result["intent"],
        confidence=result["confidence"],
        entities=result["entities"],
        is_question=result["is_question"],
        category=result["category"],
    )

    return APIResponse(
        success=True,
        data=data.model_dump(),
        message="Intent identified successfully",
    )


# ---------------------------------------------------------------------------
# 2.3  Entity extraction
# ---------------------------------------------------------------------------

@router.post(
    "/nlp/entities",
    response_model=APIResponse,
    summary="Extract named entities from text",
    description=(
        "Extract structured information (rank, marks, name, course, etc.) "
        "from a transcribed utterance."
    ),
)
async def extract_entities_endpoint(
    request: EntityRequest,
    _: None = Depends(verify_api_key),
):
    logger.info(f"Entity extraction request: text='{request.text[:60]}…'")

    try:
        # Classify intent first so entity extraction can be biased
        intent, _ = nlp_service.classify_intent(
            request.text, context=request.context or "admission"
        )
        entities = nlp_service.extract_entities(
            text=request.text,
            context=request.context or "admission",
            intent=intent,
        )

        # If the caller specified particular entity_types, filter
        if request.entity_types:
            entities = {k: v for k, v in entities.items() if k in request.entity_types}

    except NLPProcessingError as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(exc),
        )

    data = EntityData(entities=entities)

    return APIResponse(
        success=True,
        data=data.model_dump(),
        message="Entities extracted successfully",
    )


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

@router.get(
    "/health",
    response_model=APIResponse,
    summary="Service health check",
    tags=["Health"],
)
async def health_check():
    stt_ok = stt_service.is_stt_ready()
    nlp_ok = nlp_service.is_nlp_ready()

    data = HealthData(
        status="healthy" if (stt_ok and nlp_ok) else "degraded",
        service="speech-nlp-engine",
        whisper_model=settings.WHISPER_MODEL,
        spacy_model=settings.SPACY_MODEL,
        stt_ready=stt_ok,
        nlp_ready=nlp_ok,
    )

    return APIResponse(
        success=True,
        data=data.model_dump(),
        message="Health check completed",
    )
