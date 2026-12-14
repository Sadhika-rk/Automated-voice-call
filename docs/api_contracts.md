# API Contracts

This document defines the API contracts between all four team members. These contracts must be agreed upon before full integration begins.

## General API Standards

### Base URLs

| Member | Module | Base URL (Development) |
|--------|--------|------------------------|
| Member 1 | Voice Calling | `http://localhost:8000/api/v1` |
| Member 2 | Speech & NLP | `http://localhost:8001/api/v1` |
| Member 3 | Knowledge Base | `http://localhost:8002/api/v1` |
| Member 4 | Database | `http://localhost:8003/api/v1` |

### Authentication

All inter-module requests must include:

```http
Authorization: Bearer <API_KEY>
Content-Type: application/json
```

### Standard Response Format

#### Success Response
```json
{
  "success": true,
  "data": { ... },
  "message": "Operation successful",
  "timestamp": "2026-12-14T10:30:00Z"
}
```

#### Error Response
```json
{
  "success": false,
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message",
    "details": { ... }
  },
  "timestamp": "2026-12-14T10:30:00Z"
}
```

### HTTP Status Codes

| Code | Meaning | Usage |
|------|---------|-------|
| 200 | OK | Successful request |
| 201 | Created | Resource created |
| 400 | Bad Request | Invalid parameters |
| 401 | Unauthorized | Missing/invalid auth |
| 403 | Forbidden | Insufficient permissions |
| 404 | Not Found | Resource not found |
| 422 | Unprocessable Entity | Validation error |
| 500 | Internal Server Error | Server error |
| 503 | Service Unavailable | Service temporarily down |

---

## Member 1: Voice Calling & Integration APIs

### 1.1 Initiate Call

Trigger an automated call.

**Endpoint**: `POST /api/v1/calls/initiate`

**Request**:
```json
{
  "phone_number": "+919876543210",
  "category": "admission",  // "admission" or "alumni"
  "scheduled_at": "2026-12-14T14:00:00Z",  // optional, defaults to immediate
  "metadata": {
    "student_name": "John Doe",
    "enquiry_id": "ENQ123"
  }
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "call_id": "call_abc123xyz",
    "status": "initiated",
    "phone_number": "+919876543210",
    "category": "admission",
    "initiated_at": "2026-12-14T10:30:00Z"
  }
}
```

### 1.2 Get Call Status

Retrieve current status of a call.

**Endpoint**: `GET /api/v1/calls/{call_id}`

**Response**:
```json
{
  "success": true,
  "data": {
    "call_id": "call_abc123xyz",
    "phone_number": "+919876543210",
    "category": "admission",
    "status": "in_progress",
    "started_at": "2026-12-14T10:30:00Z",
    "duration": 45,
    "current_stage": "collecting_rank"
  }
}
```

### 1.3 Get Call Transcript

**Endpoint**: `GET /api/v1/calls/{call_id}/transcript`

**Response**:
```json
{
  "success": true,
  "data": {
    "call_id": "call_abc123xyz",
    "transcript": [
      {
        "speaker": "system",
        "text": "Hello! We are calling from ABC College...",
        "timestamp": "2026-12-14T10:30:00Z"
      },
      {
        "speaker": "user",
        "text": "My rank is 2500",
        "timestamp": "2026-12-14T10:30:15Z"
      }
    ]
  }
}
```

### 1.4 Webhook: Twilio Call Status

**Endpoint**: `POST /api/v1/webhooks/voice/status`

Internal endpoint for Twilio webhooks.

---

## Member 2: Speech Recognition & NLP APIs

### 2.1 Speech-to-Text Recognition

Convert audio to text with NLP analysis.

**Endpoint**: `POST /api/v1/speech/recognize`

**Request**:
```json
{
  "audio_url": "https://api.twilio.com/recordings/xyz123",
  "call_id": "call_abc123xyz",
  "context": "admission",
  "language": "en-IN",
  "expected_intent": "provide_rank"  // optional hint
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "text": "My entrance rank is 2500",
    "confidence": 0.95,
    "intent": "provide_rank",
    "entities": {
      "entrance_rank": 2500
    },
    "sentiment": "neutral",
    "is_question": false
  }
}
```

### 2.2 Identify Intent

Extract intent from already-transcribed text.

**Endpoint**: `POST /api/v1/nlp/intent`

**Request**:
```json
{
  "text": "What is the fee structure for Computer Science?",
  "context": "admission"
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "intent": "ask_fee_structure",
    "confidence": 0.92,
    "entities": {
      "course": "Computer Science"
    },
    "is_question": true,
    "category": "fee_related"
  }
}
```

### 2.3 Extract Entities

Extract specific information from text.

**Endpoint**: `POST /api/v1/nlp/entities`

**Request**:
```json
{
  "text": "I scored 85.5 percent in my 12th standard",
  "entity_types": ["percentage", "marks", "academic_level"]
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "entities": {
      "marks": 85.5,
      "academic_level": "12th standard"
    }
  }
}
```

---

## Member 3: Knowledge Base & QA APIs

### 3.1 Answer Question

Get answer from knowledge base.

**Endpoint**: `POST /api/v1/qa/answer`

**Request**:
```json
{
  "question": "What is the fee structure for Computer Science?",
  "category": "admission",
  "context": {
    "course": "Computer Science",
    "caller_category": "prospective_student"
  },
  "filters": {
    "year": "2024-25"
  }
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "answer": "The total fee for the B.Tech Computer Science program is ₹4,50,000 per year. This includes tuition fees of ₹4,00,000 and other charges of ₹50,000.",
    "confidence": 0.95,
    "sources": [
      {
        "document": "fee_structure_2024.pdf",
        "page": 3
      }
    ],
    "related_questions": [
      "Are scholarships available?",
      "What is the hostel fee?"
    ]
  }
}
```

### 3.2 Check Eligibility

Check if student is eligible based on collected info.

**Endpoint**: `POST /api/v1/qa/eligibility`

**Request**:
```json
{
  "rank": 2500,
  "marks_12th": 85.5,
  "category": "General",
  "preferred_course": "Computer Science"
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "eligible": true,
    "eligibility_status": "qualified",
    "cutoff_rank": 3000,
    "message": "You are eligible for admission to B.Tech Computer Science program.",
    "next_steps": [
      "Complete online application",
      "Upload required documents",
      "Pay application fee"
    ]
  }
}
```

### 3.3 Get Course Information

**Endpoint**: `GET /api/v1/qa/courses/{course_name}`

**Response**:
```json
{
  "success": true,
  "data": {
    "course_name": "Computer Science",
    "full_name": "Bachelor of Technology in Computer Science",
    "duration": "4 years",
    "eligibility": "Rank under 3000",
    "fee": "₹4,50,000 per year",
    "seats": 120,
    "description": "..."
  }
}
```

### 3.4 Search Knowledge Base

**Endpoint**: `POST /api/v1/qa/search`

**Request**:
```json
{
  "query": "scholarship",
  "category": "admission",
  "limit": 5
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "results": [
      {
        "title": "Merit Scholarship",
        "content": "...",
        "relevance": 0.95
      }
    ]
  }
}
```

---

## Member 4: Database & Response Management APIs

### 4.1 Store Call Information

Save complete call record.

**Endpoint**: `POST /api/v1/calls/store`

**Request**:
```json
{
  "call_id": "call_abc123xyz",
  "phone_number": "+919876543210",
  "category": "admission",
  "status": "completed",
  "started_at": "2026-12-14T10:30:00Z",
  "ended_at": "2026-12-14T10:35:00Z",
  "duration": 300,
  "transcript": "Full conversation text...",
  "recording_url": "https://api.twilio.com/recordings/rec123",
  "collected_data": {
    "name": "John Doe",
    "rank": 2500,
    "marks": 85.5,
    "preferred_course": "Computer Science"
  }
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "call_id": "call_abc123xyz",
    "stored_at": "2026-12-14T10:35:05Z"
  }
}
```

### 4.2 Store Admission Response

**Endpoint**: `POST /api/v1/responses/admission`

**Request**:
```json
{
  "call_id": "call_abc123xyz",
  "phone_number": "+919876543210",
  "name": "John Doe",
  "email": "john@example.com",
  "entrance_rank": 2500,
  "marks_12th": 85.5,
  "preferred_course": "Computer Science",
  "alternate_course": "Information Technology",
  "category": "General",
  "follow_up_required": true
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "response_id": "resp_xyz789",
    "call_id": "call_abc123xyz",
    "created_at": "2026-12-14T10:35:00Z"
  }
}
```

### 4.3 Store Alumni Response

**Endpoint**: `POST /api/v1/responses/alumni`

**Request**:
```json
{
  "call_id": "call_abc123xyz",
  "phone_number": "+919876543210",
  "name": "Jane Smith",
  "graduation_year": 2020,
  "degree": "B.Tech Computer Science",
  "employment_status": "employed",
  "organization": "ABC Technologies",
  "designation": "Software Engineer",
  "higher_studies": false,
  "salary_range": "5-10 LPA"
}
```

**Response**:
```json
{
  "success": true,
  "data": {
    "response_id": "resp_alumni123",
    "call_id": "call_abc123xyz"
  }
}
```

### 4.4 Get Call History

**Endpoint**: `GET /api/v1/calls/history`

**Query Parameters**:
- `category`: admission|alumni
- `status`: completed|failed|in_progress
- `from_date`: ISO date
- `to_date`: ISO date
- `page`: integer
- `limit`: integer

**Response**:
```json
{
  "success": true,
  "data": {
    "calls": [
      {
        "call_id": "call_abc123",
        "phone_number": "+919876543210",
        "category": "admission",
        "status": "completed",
        "started_at": "2026-12-14T10:30:00Z",
        "duration": 300
      }
    ],
    "pagination": {
      "page": 1,
      "limit": 20,
      "total": 150,
      "pages": 8
    }
  }
}
```

### 4.5 Update Call Status

**Endpoint**: `PATCH /api/v1/calls/{call_id}/status`

**Request**:
```json
{
  "status": "completed",
  "follow_up_required": true,
  "notes": "Student interested, needs more information"
}
```

### 4.6 Get Dashboard Statistics

**Endpoint**: `GET /api/v1/dashboard/stats`

**Response**:
```json
{
  "success": true,
  "data": {
    "total_calls": 150,
    "completed_calls": 120,
    "failed_calls": 20,
    "in_progress_calls": 10,
    "admission_calls": 100,
    "alumni_calls": 50,
    "avg_duration": 240,
    "success_rate": 0.80
  }
}
```

---

## Common Error Codes

| Code | Message | Action |
|------|---------|--------|
| `INVALID_PHONE` | Invalid phone number format | Validate phone number |
| `CALL_NOT_FOUND` | Call ID not found | Check call ID |
| `AUDIO_UNAVAILABLE` | Audio recording not available | Wait or retry |
| `SERVICE_UNAVAILABLE` | Member service not responding | Use fallback or retry |
| `RATE_LIMIT_EXCEEDED` | Too many requests | Implement throttling |
| `INVALID_CATEGORY` | Invalid call category | Use "admission" or "alumni" |
| `UNAUTHORIZED` | Missing or invalid API key | Check authentication |

---

## Integration Testing Checklist

### Member 1 ↔ Member 2
- [ ] Send audio URL and receive transcription
- [ ] Handle speech recognition failure
- [ ] Extract entities correctly
- [ ] Identify questions vs answers

### Member 1 ↔ Member 3
- [ ] Send question and receive answer
- [ ] Handle unavailable information
- [ ] Check eligibility correctly
- [ ] Get course information

### Member 1 ↔ Member 4
- [ ] Store admission responses
- [ ] Store alumni responses
- [ ] Update call status
- [ ] Retrieve call history

### End-to-End
- [ ] Complete admission call workflow
- [ ] Complete alumni call workflow
- [ ] Handle API failures gracefully
- [ ] Maintain data consistency

---

## Versioning

API versioning follows semantic versioning: `/api/v{major}/...`

Current version: **v1**

Breaking changes will increment the major version.

---

## Mock Data for Development

Each member should provide mock/stub endpoints returning sample data for integration testing before the actual implementation is complete.

**Example Mock Response** (Member 2):
```python
# Mock endpoint for testing
@app.post("/api/v1/speech/recognize")
async def mock_recognize():
    return {
        "success": True,
        "data": {
            "text": "My rank is 2500",
            "confidence": 0.95,
            "intent": "provide_rank",
            "entities": {"entrance_rank": 2500}
        }
    }
```

---

**Document Version**: 1.0  
**Last Updated**: December 2026  
**Status**: Draft - Pending team approval  
**Next Review**: Before Week 3
