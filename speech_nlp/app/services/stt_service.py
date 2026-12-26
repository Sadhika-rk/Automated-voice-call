"""
Speech-to-Text Service using OpenAI Whisper.
Member 2: Speech Recognition & NLP Module

Responsibilities
----------------
- Download an audio file from a URL (Twilio recording URL with HTTP Basic auth).
- Run Whisper transcription and return the transcript with a confidence score.
- Whisper does not natively expose a word-level confidence in the standard API,
  so we derive an approximate score from the per-segment no_speech_prob values.
"""

import io
import logging
import os
import tempfile
from typing import Optional, Tuple

import requests

from app.config.settings import settings
from app.utils.exceptions import AudioDownloadError, TranscriptionError

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# Lazy model loader — Whisper is loaded once at first use to avoid
# long startup times in development.
# ---------------------------------------------------------------------------

_whisper_model = None
_whisper_ready = False


def _load_whisper():
    """Load the Whisper model (once per process)."""
    global _whisper_model, _whisper_ready
    if _whisper_model is not None:
        return _whisper_model

    try:
        import whisper  # openai-whisper

        logger.info(
            f"Loading Whisper model '{settings.WHISPER_MODEL}' "
            f"on device '{settings.WHISPER_DEVICE}' …"
        )
        _whisper_model = whisper.load_model(
            settings.WHISPER_MODEL,
            device=settings.WHISPER_DEVICE,
        )
        _whisper_ready = True
        logger.info("Whisper model loaded successfully.")
    except ImportError:
        logger.error(
            "openai-whisper is not installed. "
            "Run: pip install openai-whisper"
        )
        raise
    except Exception as exc:
        logger.error(f"Failed to load Whisper model: {exc}", exc_info=True)
        raise

    return _whisper_model


def is_stt_ready() -> bool:
    """Return True if the Whisper model has been successfully loaded."""
    return _whisper_ready


# ---------------------------------------------------------------------------
# Audio downloading
# ---------------------------------------------------------------------------

def download_audio(audio_url: str) -> bytes:
    """
    Download audio from *audio_url* and return the raw bytes.

    Twilio recording URLs require HTTP Basic Auth using
    (TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN).  If those settings are
    empty we still attempt an unauthenticated request (useful in dev/tests).

    Parameters
    ----------
    audio_url : str
        A publicly accessible URL or a Twilio recording URL.

    Returns
    -------
    bytes
        Raw audio content.

    Raises
    ------
    AudioDownloadError
        If the download fails for any reason.
    """
    try:
        auth: Optional[Tuple[str, str]] = None
        if settings.TWILIO_ACCOUNT_SID and settings.TWILIO_AUTH_TOKEN:
            auth = (settings.TWILIO_ACCOUNT_SID, settings.TWILIO_AUTH_TOKEN)

        logger.debug(f"Downloading audio from {audio_url}")
        response = requests.get(
            audio_url,
            auth=auth,
            timeout=settings.AUDIO_DOWNLOAD_TIMEOUT,
            stream=True,
        )
        response.raise_for_status()
        audio_bytes = response.content
        logger.debug(f"Downloaded {len(audio_bytes):,} bytes of audio")
        return audio_bytes

    except requests.HTTPError as exc:
        raise AudioDownloadError(
            f"HTTP {exc.response.status_code} while downloading audio: {audio_url}"
        ) from exc
    except requests.RequestException as exc:
        raise AudioDownloadError(
            f"Network error while downloading audio: {exc}"
        ) from exc


# ---------------------------------------------------------------------------
# Transcription
# ---------------------------------------------------------------------------

def transcribe_audio(audio_bytes: bytes, language: str = "en") -> Tuple[str, float]:
    """
    Transcribe *audio_bytes* using Whisper.

    Parameters
    ----------
    audio_bytes : bytes
        Raw audio (WAV, MP3, OGG, etc. — Whisper handles most formats via ffmpeg).
    language : str
        BCP-47 language code hint, e.g. "en" or "en-IN".
        Whisper only uses the ISO-639-1 part (first 2 chars).

    Returns
    -------
    (text, confidence) : Tuple[str, float]
        *text*       — full transcription string (stripped).
        *confidence* — approximate confidence in [0, 1].
                       Derived from 1 - mean(no_speech_prob) across segments.

    Raises
    ------
    TranscriptionError
        If Whisper fails or the model is not loaded.
    """
    model = _load_whisper()

    # Whisper needs a file path or a numpy array — write bytes to a temp file.
    try:
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tmp:
            tmp.write(audio_bytes)
            tmp_path = tmp.name

        # Use only the first two characters of the language tag
        lang_hint = language[:2] if language else "en"

        logger.debug(f"Transcribing audio (language hint: '{lang_hint}') …")
        result = model.transcribe(
            tmp_path,
            language=lang_hint,
            fp16=False,  # fp16 may cause issues on CPU
            verbose=False,
        )

        text: str = result.get("text", "").strip()

        # Derive confidence from per-segment no_speech_prob
        segments = result.get("segments", [])
        if segments:
            avg_no_speech = sum(
                s.get("no_speech_prob", 0.0) for s in segments
            ) / len(segments)
            confidence = round(1.0 - avg_no_speech, 4)
        else:
            # No segments means very short or silent audio
            confidence = 0.0

        logger.info(f"Transcribed text: '{text}' (confidence: {confidence:.2f})")
        return text, confidence

    except Exception as exc:
        raise TranscriptionError(
            f"Whisper transcription failed: {exc}"
        ) from exc
    finally:
        # Always clean up the temporary file
        try:
            os.unlink(tmp_path)
        except Exception:
            pass


# ---------------------------------------------------------------------------
# High-level convenience function used by the route handlers
# ---------------------------------------------------------------------------

async def speech_to_text(audio_url: str, language: str = "en-IN") -> Tuple[str, float]:
    """
    Download audio from *audio_url* and return (transcript, confidence).

    This is the main entry point called by the speech route handler.
    It is an async function so it integrates cleanly with FastAPI, but the
    underlying Whisper inference runs synchronously (CPU-bound).

    For a production system with high concurrency, wrap the synchronous
    ``transcribe_audio`` call in ``asyncio.get_event_loop().run_in_executor``
    with a thread pool to avoid blocking the event loop.
    """
    audio_bytes = download_audio(audio_url)
    text, confidence = transcribe_audio(audio_bytes, language=language)
    return text, confidence
