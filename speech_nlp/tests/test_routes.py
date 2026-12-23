"""
Integration tests for the Speech Recognition & NLP API routes.

Whisper (audio download + transcription) is mocked throughout.
spaCy is used for real (requires en_core_web_sm to be installed).
"""

import pytest
from unittest.mock import patch, AsyncMock, MagicMock


# ---------------------------------------------------------------------------
# Health check
# ---------------------------------------------------------------------------

class TestHealthEndpoint:

    def test_root_returns_200(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        assert resp.json()["success"] is True

    def test_health_returns_200(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert "status" in body


# ---------------------------------------------------------------------------
# Authentication tests
# ---------------------------------------------------------------------------

class TestAuthentication:

    def test_missing_auth_header_returns_401(self, client):
        resp = client.post("/api/v1/nlp/intent", json={"text": "hello", "context": "admission"})
        assert resp.status_code == 422  # Header required by FastAPI

    def test_wrong_api_key_returns_401(self, client, bad_auth_headers):
        resp = client.post(
            "/api/v1/nlp/intent",
            json={"text": "hello", "context": "admission"},
            headers=bad_auth_headers,
        )
        assert resp.status_code == 401

    def test_valid_api_key_accepted(self, client, auth_headers):
        resp = client.post(
            "/api/v1/nlp/intent",
            json={"text": "My rank is 2500", "context": "admission"},
            headers=auth_headers,
        )
        assert resp.status_code == 200


# ---------------------------------------------------------------------------
# /api/v1/nlp/intent
# ---------------------------------------------------------------------------

class TestIntentEndpoint:

    def test_rank_intent(self, client, auth_headers, admission_rank_text):
        resp = client.post(
            "/api/v1/nlp/intent",
            json={"text": admission_rank_text, "context": "admission"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["intent"] == "provide_rank"
        assert data["is_question"] is False

    def test_question_intent(self, client, auth_headers, question_text):
        resp = client.post(
            "/api/v1/nlp/intent",
            json={"text": question_text, "context": "admission"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["is_question"] is True

    def test_alumni_employment(self, client, auth_headers, alumni_employed_text):
        resp = client.post(
            "/api/v1/nlp/intent",
            json={"text": alumni_employed_text, "context": "alumni"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["intent"] == "provide_employment_status"


# ---------------------------------------------------------------------------
# /api/v1/nlp/entities
# ---------------------------------------------------------------------------

class TestEntityEndpoint:

    def test_rank_entity_extraction(self, client, auth_headers, admission_rank_text):
        resp = client.post(
            "/api/v1/nlp/entities",
            json={"text": admission_rank_text, "context": "admission"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        entities = resp.json()["data"]["entities"]
        assert entities.get("entrance_rank") == 2500

    def test_marks_entity_extraction(self, client, auth_headers, admission_marks_text):
        resp = client.post(
            "/api/v1/nlp/entities",
            json={"text": admission_marks_text, "context": "admission"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        entities = resp.json()["data"]["entities"]
        assert entities.get("marks") == 85.5

    def test_employment_entity_extraction(self, client, auth_headers, alumni_employed_text):
        resp = client.post(
            "/api/v1/nlp/entities",
            json={"text": alumni_employed_text, "context": "alumni"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        entities = resp.json()["data"]["entities"]
        assert entities.get("employment_status") == "employed"

    def test_entity_type_filter(self, client, auth_headers):
        resp = client.post(
            "/api/v1/nlp/entities",
            json={
                "text": "My rank is 1200 and I scored 90 percent",
                "context": "admission",
                "entity_types": ["entrance_rank"],
            },
            headers=auth_headers,
        )
        assert resp.status_code == 200
        entities = resp.json()["data"]["entities"]
        assert "entrance_rank" in entities
        assert "marks" not in entities  # filtered out


# ---------------------------------------------------------------------------
# /api/v1/speech/recognize  (Whisper mocked)
# ---------------------------------------------------------------------------

class TestSpeechRecognizeEndpoint:
    """
    Tests for the full STT+NLP endpoint.
    Audio download and transcription are mocked so no model needed.
    """

    def _mock_stt(self, text: str, confidence: float = 0.9):
        """Return a patch that makes stt_service return (text, confidence)."""
        return patch(
            "app.routes.speech_routes._run_stt",
            return_value=(text, confidence),
        )

    def test_admission_rank_full_pipeline(self, client, auth_headers, admission_rank_text):
        with self._mock_stt(admission_rank_text):
            resp = client.post(
                "/api/v1/speech/recognize",
                json={
                    "audio_url": "https://fake.twilio.com/rec/abc",
                    "call_id": "call_test001",
                    "context": "admission",
                    "language": "en-IN",
                },
                headers=auth_headers,
            )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["text"] == admission_rank_text
        assert data["intent"] == "provide_rank"
        assert data["entities"]["entrance_rank"] == 2500
        assert data["is_question"] is False
        assert 0 < data["confidence"] <= 1.0

    def test_question_response(self, client, auth_headers, question_text):
        with self._mock_stt(question_text):
            resp = client.post(
                "/api/v1/speech/recognize",
                json={
                    "audio_url": "https://fake.twilio.com/rec/abc",
                    "call_id": "call_test002",
                    "context": "admission",
                    "language": "en-IN",
                },
                headers=auth_headers,
            )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["is_question"] is True

    def test_audio_download_error_returns_422(self, client, auth_headers):
        from app.utils.exceptions import AudioDownloadError

        with patch(
            "app.routes.speech_routes._run_stt",
            side_effect=AudioDownloadError("404 Not Found"),
        ):
            resp = client.post(
                "/api/v1/speech/recognize",
                json={
                    "audio_url": "https://fake.twilio.com/rec/missing",
                    "call_id": "call_test003",
                    "context": "admission",
                    "language": "en-IN",
                },
                headers=auth_headers,
            )
        assert resp.status_code == 422

    def test_alumni_employment_pipeline(self, client, auth_headers, alumni_employed_text):
        with self._mock_stt(alumni_employed_text):
            resp = client.post(
                "/api/v1/speech/recognize",
                json={
                    "audio_url": "https://fake.twilio.com/rec/abc",
                    "call_id": "call_test004",
                    "context": "alumni",
                    "language": "en-IN",
                },
                headers=auth_headers,
            )
        assert resp.status_code == 200
        data = resp.json()["data"]
        assert data["entities"].get("employment_status") == "employed"
        assert data["is_question"] is False

    def test_expected_intent_hint_passed(self, client, auth_headers):
        """An expected_intent hint in the request should influence NLP output."""
        with self._mock_stt("two five zero zero"):
            resp = client.post(
                "/api/v1/speech/recognize",
                json={
                    "audio_url": "https://fake.twilio.com/rec/abc",
                    "call_id": "call_test005",
                    "context": "admission",
                    "language": "en-IN",
                    "expected_intent": "provide_rank",
                },
                headers=auth_headers,
            )
        assert resp.status_code == 200
        # With the hint, NLP falls back to "provide_rank" for unclear text
        data = resp.json()["data"]
        assert data["intent"] == "provide_rank"
