# Member 2 — Speech Recognition & NLP Module: Implementation Guide

## Overview

This module converts the user's spoken responses into structured data that Member 1's conversation engine can understand and act on. It runs as a standalone FastAPI service on **port 8001**.

```
Member 1 (port 8000)
   │  POST /api/v1/speech/recognize
   ▼
Member 2 (port 8001)  ← You are here
   │  1. Download audio from Twilio URL
   │  2. Whisper STT  → transcript
   │  3. spaCy NLP   → intent + entities
   └→ Return { text, confidence, intent, entities, sentiment, is_question }
```

---

## Project Structure

```
speech_nlp/
├── main.py                        # FastAPI entry point (port 8001)
├── requirements.txt
├── pytest.ini
├── setup_models.py                # One-time model download helper
├── .env.example                   # Copy to .env and fill in values
├── app/
│   ├── config/
│   │   └── settings.py            # Pydantic-settings config
│   ├── models/
│   │   └── schemas.py             # Pydantic request/response models
│   ├── routes/
│   │   └── speech_routes.py       # API route handlers
│   ├── services/
│   │   ├── stt_service.py         # Whisper STT logic
│   │   └── nlp_service.py         # Intent + entity + sentiment logic
│   └── utils/
│       ├── exceptions.py
│       └── logger.py
└── tests/
    ├── conftest.py
    ├── test_nlp_service.py        # Unit tests (no network/GPU needed)
    ├── test_stt_service.py        # STT unit tests (Whisper mocked)
    └── test_routes.py             # API integration tests (Whisper mocked)
```

---

## Setup

### 1. Prerequisites

- Python 3.10+
- **ffmpeg** installed on the system (required by Whisper for audio decoding)
  - Windows: `winget install ffmpeg`  or  `choco install ffmpeg`
  - Linux/Mac: `sudo apt install ffmpeg`

### 2. Install Python dependencies

```bash
cd speech_nlp
pip install -r requirements.txt
```

### 3. Download ML models (one-time)

```bash
python setup_models.py
```

This downloads:
- `en_core_web_sm` — the spaCy English NLP model (~12 MB)
- Whisper `base` weights — (~150 MB, stored in `~/.cache/whisper/`)

### 4. Configure environment

```bash
cp .env.example .env
# Edit .env — set TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN
```

### 5. Run the service

```bash
python main.py
# Service starts at http://localhost:8001
# Swagger docs: http://localhost:8001/docs
```

---

## API Endpoints

### `POST /api/v1/speech/recognize`

Called by Member 1 on every user response. Downloads the Twilio recording, runs Whisper, then runs the NLP pipeline.

**Request**
```json
{
  "audio_url": "https://api.twilio.com/recordings/RExxxxx",
  "call_id": "call_abc123",
  "context": "admission",
  "language": "en-IN",
  "expected_intent": "provide_rank"
}
```

**Response**
```json
{
  "success": true,
  "data": {
    "text": "My entrance rank is 2500",
    "confidence": 0.87,
    "intent": "provide_rank",
    "entities": { "entrance_rank": 2500 },
    "sentiment": "neutral",
    "is_question": false
  }
}
```

### `POST /api/v1/nlp/intent`

Classify intent from already-transcribed text (for direct testing).

### `POST /api/v1/nlp/entities`

Extract entities from text, with optional `entity_types` filter.

### `GET /health`

Returns `stt_ready` and `nlp_ready` flags.

---

## Entity Field Names

These must match **exactly** what Member 1's `ConversationService` expects:

| Context   | Field             | Type           | Example Value       |
|-----------|-------------------|----------------|---------------------|
| admission | `name`            | `str`          | `"John Doe"`        |
| admission | `entrance_rank`   | `int`          | `2500`              |
| admission | `marks`           | `float`        | `85.5`              |
| admission | `course`          | `str`          | `"Computer Science"`|
| alumni    | `name`            | `str`          | `"Jane Smith"`      |
| alumni    | `employment_status` | `str`        | `"employed"`        |
| alumni    | `organization`    | `str`          | `"Infosys"`         |
| alumni    | `higher_studies`  | `bool`         | `true`              |

---

## Intent Labels

| Intent                    | Triggered by                          |
|---------------------------|---------------------------------------|
| `provide_name`            | "My name is …"                        |
| `provide_rank`            | "My rank is 2500"                     |
| `provide_marks`           | "I scored 85 percent"                 |
| `provide_course`          | "I want Computer Science"             |
| `provide_employment_status` | "I am working at …"               |
| `provide_organization`    | "I work for Infosys"                  |
| `provide_higher_studies`  | "I am pursuing M.Tech"                |
| `provide_yes`             | "Yes", "Sure", "Absolutely"           |
| `provide_no`              | "No", "Nope"                          |
| `ask_fee`                 | "What is the fee?"                    |
| `ask_scholarship`         | "Are scholarships available?"         |
| `ask_hostel`              | "Is hostel available?"                |
| `ask_placement`           | "What is the placement package?"      |
| `ask_eligibility`         | "Am I eligible?"                      |
| `ask_cutoff`              | "What is the cutoff rank?"            |
| `greeting`                | "Hello", "Hi"                         |
| `farewell`                | "Thank you", "Bye"                    |
| `unclear`                 | Anything that doesn't match patterns  |

---

## Running Tests

```bash
cd speech_nlp
pytest tests/ -v
```

The NLP and route tests do **not** require a GPU or network — Whisper is mocked.

---

## Whisper Model Selection

| Model  | Size   | Speed (CPU) | Accuracy |
|--------|--------|-------------|----------|
| tiny   | 39 MB  | Fastest     | Lower    |
| base   | 74 MB  | Fast        | Good ✅  |
| small  | 244 MB | Moderate    | Better   |
| medium | 769 MB | Slow        | High     |

For the project demo, **`base`** is recommended. Change `WHISPER_MODEL` in `.env` to upgrade.

---

## Integration with Member 1

Member 1 calls this service from `integration_service.py`:

```python
# integration_service.recognize_speech() sends:
{
    "audio_url": recording_url,
    "call_id": call_id,
    "context": conversation.category,  # "admission" or "alumni"
    "language": settings.TTS_LANGUAGE,  # "en-IN"
}
# and reads response["data"] directly
```

Ensure Member 1's `.env` has:
```
SPEECH_NLP_API_URL=http://localhost:8001/api/v1
SPEECH_NLP_API_KEY=member2-api-key
```

The API key must match `API_KEY` in this service's `.env`.
