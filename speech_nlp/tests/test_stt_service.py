"""
Unit tests for the STT service.

Whisper inference is mocked so these tests run without a GPU or model download.
"""

import pytest
from unittest.mock import MagicMock, patch


class TestDownloadAudio:
    """Tests for stt_service.download_audio()"""

    def test_successful_download(self):
        """Happy path: requests.get returns 200 with content."""
        from app.services.stt_service import download_audio
        from app.utils.exceptions import AudioDownloadError

        fake_response = MagicMock()
        fake_response.status_code = 200
        fake_response.content = b"fake-audio-bytes"
        fake_response.raise_for_status = MagicMock()

        with patch("app.services.stt_service.requests.get", return_value=fake_response):
            result = download_audio("http://example.com/audio.wav")

        assert result == b"fake-audio-bytes"

    def test_http_error_raises_audio_download_error(self):
        """Non-200 responses are raised as AudioDownloadError."""
        import requests
        from app.services.stt_service import download_audio
        from app.utils.exceptions import AudioDownloadError

        fake_response = MagicMock()
        fake_response.status_code = 404
        fake_response.raise_for_status.side_effect = requests.HTTPError(
            response=fake_response
        )

        with patch("app.services.stt_service.requests.get", return_value=fake_response):
            with pytest.raises(AudioDownloadError):
                download_audio("http://example.com/missing.wav")

    def test_network_error_raises_audio_download_error(self):
        import requests
        from app.services.stt_service import download_audio
        from app.utils.exceptions import AudioDownloadError

        with patch(
            "app.services.stt_service.requests.get",
            side_effect=requests.ConnectionError("refused"),
        ):
            with pytest.raises(AudioDownloadError):
                download_audio("http://unreachable.local/audio.wav")


class TestTranscribeAudio:
    """Tests for stt_service.transcribe_audio()"""

    def test_transcription_returns_text_and_confidence(self):
        """Whisper model is mocked; transcribe_audio should parse its output."""
        from app.services import stt_service
        from app.utils.exceptions import TranscriptionError

        # Mock the Whisper model
        mock_model = MagicMock()
        mock_model.transcribe.return_value = {
            "text": " My rank is 2500",
            "segments": [
                {"no_speech_prob": 0.05},
                {"no_speech_prob": 0.10},
            ],
        }
        # Inject the mock
        stt_service._whisper_model = mock_model
        stt_service._whisper_ready = True

        text, conf = stt_service.transcribe_audio(b"fake-wav", language="en")

        assert text == "My rank is 2500"
        assert 0.8 < conf <= 1.0  # 1 - mean(0.05, 0.10) = 0.925

    def test_empty_segments_gives_zero_confidence(self):
        from app.services import stt_service

        mock_model = MagicMock()
        mock_model.transcribe.return_value = {"text": "", "segments": []}
        stt_service._whisper_model = mock_model
        stt_service._whisper_ready = True

        text, conf = stt_service.transcribe_audio(b"silent-audio", language="en")
        assert text == ""
        assert conf == 0.0

    def test_model_exception_raises_transcription_error(self):
        from app.services import stt_service
        from app.utils.exceptions import TranscriptionError

        mock_model = MagicMock()
        mock_model.transcribe.side_effect = RuntimeError("CUDA error")
        stt_service._whisper_model = mock_model
        stt_service._whisper_ready = True

        with pytest.raises(TranscriptionError):
            stt_service.transcribe_audio(b"bad-audio", language="en")
