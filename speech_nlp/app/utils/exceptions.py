"""
Custom exceptions for the Speech Recognition & NLP service.
Member 2: Speech Recognition & NLP Module
"""


class AudioDownloadError(Exception):
    """Raised when the audio file cannot be downloaded from the given URL."""
    pass


class TranscriptionError(Exception):
    """Raised when Whisper fails to transcribe the audio."""
    pass


class NLPProcessingError(Exception):
    """Raised when spaCy NLP processing fails."""
    pass


class AuthenticationError(Exception):
    """Raised when API key validation fails."""
    pass


class ValidationError(Exception):
    """Raised when request payload is invalid."""
    pass
