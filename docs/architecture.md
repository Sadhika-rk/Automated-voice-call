# System Architecture

## Overview

The Intelligent Voice Call Automation System is designed as a modular, microservice-oriented application with four main components developed by team members, all integrated through a central voice calling engine.

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        External Users                            │
│              (Prospective Students & Alumni)                     │
└───────────────────────────┬─────────────────────────────────────┘
                            │ Phone Call
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Twilio Voice API                            │
│                   (Voice Gateway)                                │
└───────────────────────────┬─────────────────────────────────────┘
                            │ Webhooks
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                 Member 1: Voice Calling Engine                   │
│                     (FastAPI Application)                        │
│                                                                  │
│  ┌────────────────────┐  ┌────────────────────────────────┐   │
│  │  Call Manager      │  │  Conversation Controller       │   │
│  │  - Initiate calls  │  │  - Question sequencing         │   │
│  │  - Track status    │  │  - State management            │   │
│  │  - Handle webhooks │  │  - Flow control                │   │
│  └────────────────────┘  └────────────────────────────────┘   │
│                                                                  │
│  ┌────────────────────┐  ┌────────────────────────────────┐   │
│  │  TTS Service       │  │  Integration Service           │   │
│  │  - Text-to-speech  │  │  - Member 2 integration        │   │
│  │  - Voice synthesis │  │  - Member 3 integration        │   │
│  └────────────────────┘  │  - Member 4 integration        │   │
│                           └────────────────────────────────┘   │
│                                                                  │
│  ┌────────────────────┐  ┌────────────────────────────────┐   │
│  │  Admission         │  │  Alumni                        │   │
│  │  Workflow          │  │  Workflow                      │   │
│  └────────────────────┘  └────────────────────────────────┘   │
└──────────┬─────────┬─────────────┬──────────────────────┬──────┘
           │         │             │                      │
           ▼         ▼             ▼                      ▼
┌──────────────┐ ┌───────────┐ ┌───────────────┐ ┌──────────────┐
│   Member 2   │ │ Member 3  │ │   Member 4    │ │    Admin     │
│              │ │           │ │               │ │   Dashboard  │
│  Speech-to-  │ │ Knowledge │ │   Database &  │ │   (React)    │
│  Text & NLP  │ │  Base &   │ │   Response    │ │              │
│              │ │  QA       │ │   Management  │ │              │
└──────────────┘ └───────────┘ └───────────────┘ └──────────────┘
```

## Component Details

### 1. Voice Calling Engine (Member 1 - Team Leader)

**Responsibilities:**
- Automated call initiation
- Voice provider (Twilio) integration
- Text-to-speech generation
- Conversation orchestration
- Workflow management (admission & alumni)
- System integration

**Technology:**
- Python FastAPI
- Twilio Python SDK
- Async/await for concurrent call handling

**Key Modules:**

#### a) Call Manager
- Initiates outbound calls
- Manages call lifecycle (initiated → ringing → answered → in-progress → completed)
- Handles Twilio webhooks
- Tracks call status and duration

#### b) Conversation Controller
- Maintains conversation state
- Determines next question based on responses
- Handles unexpected inputs
- Manages conversation timeouts

#### c) TTS Service
- Converts text to natural speech
- Plays audio during calls
- Configures voice characteristics

#### d) Workflow Services
- **Admission Workflow**: Collects rank, marks, course preference
- **Alumni Workflow**: Collects employment, education status

#### e) Integration Service
- Communicates with Member 2 for speech recognition
- Queries Member 3 for question answering
- Stores data via Member 4's APIs

### 2. Speech Recognition & NLP (Member 2)

**Responsibilities:**
- Convert speech to text
- Extract intents and entities
- Identify question vs answer
- Handle unclear audio

**Integration Points:**
- Receives audio URLs from Member 1
- Returns structured text + NLP analysis

**API Contract:**
```
POST /api/v1/speech/recognize
Request: { audio_url, call_id, context }
Response: { text, intent, entities, confidence }
```

### 3. Knowledge Base & QA (Member 3)

**Responsibilities:**
- Store admission information
- Answer student questions
- Provide eligibility information
- Retrieve fee structure, scholarships

**Integration Points:**
- Receives questions from Member 1
- Returns natural language answers

**API Contract:**
```
POST /api/v1/qa/answer
Request: { question, category, context }
Response: { answer, confidence, sources }
```

### 4. Database & Response Management (Member 4)

**Responsibilities:**
- Store call records
- Maintain conversation transcripts
- Manage follow-ups
- Provide admin dashboard

**Integration Points:**
- Receives call data from Member 1
- Provides query APIs for dashboard

**API Contract:**
```
POST /api/v1/calls/store
Request: { call_id, recipient, category, status, transcript, data }
Response: { success, call_id }
```

### 5. Admin Dashboard (Frontend)

**Responsibilities:**
- Initiate calls
- View call history
- Monitor call status
- Review transcripts
- Manage follow-ups

**Technology:**
- React with TypeScript
- Tailwind CSS
- Axios for API calls

## Data Flow

### Admission Call Flow

```
1. Admin initiates call
   └─> Member 1: Call Manager
   
2. Twilio connects call
   └─> Webhook to Member 1
   
3. Member 1: TTS plays greeting
   └─> "Hello! We are calling from ABC College..."
   
4. Member 1: TTS asks question
   └─> "May I know your entrance examination rank?"
   
5. Student responds
   └─> Audio recorded by Twilio
   
6. Member 1 → Member 2: Send audio
   └─> Speech Recognition
   └─> NLP Extraction
   └─> Returns: { text: "My rank is 2500", entities: { rank: 2500 } }
   
7. Member 1: Update conversation state
   └─> Store rank in session
   └─> Determine next question
   
8. Student asks question
   └─> "What is the fee structure?"
   
9. Member 1 → Member 2: Recognize speech
   └─> Returns: { text: "What is the fee structure?", intent: "ask_fee" }
   
10. Member 1 → Member 3: Answer question
    └─> Returns: { answer: "The fee structure is..." }
    
11. Member 1: TTS speaks answer
    └─> Continues conversation
    
12. Conversation completes
    └─> Member 1 → Member 4: Store complete conversation
    └─> Call ends
```

## Communication Protocols

### Synchronous Communication (REST APIs)
- Member 1 ↔ Member 2: HTTP POST requests
- Member 1 ↔ Member 3: HTTP POST requests
- Member 1 ↔ Member 4: HTTP POST/GET requests
- Frontend ↔ Backend: HTTP REST API

### Webhook Communication
- Twilio → Member 1: HTTP POST webhooks for call events

### Authentication
- JWT tokens for admin dashboard
- API keys for inter-module communication
- Twilio signature verification for webhooks

## State Management

### Call State
```python
{
  "call_id": "unique-id",
  "session_id": "session-id",
  "phone_number": "+91XXXXXXXXXX",
  "category": "admission|alumni",
  "status": "initiated|ringing|answered|in_progress|completed|failed",
  "current_question": 2,
  "conversation_state": {
    "rank": 2500,
    "course": "Computer Science",
    "marks": 85.5
  },
  "started_at": "2026-12-14T10:00:00Z",
  "duration": 120
}
```

### Conversation State
- Maintained in memory during call (Redis or in-process)
- Persisted to database after completion
- Allows resume on reconnection (if needed)

## Error Handling Strategy

### Retry Logic
- Failed API calls: 3 retries with exponential backoff
- Failed TTS generation: Use fallback voice
- Failed speech recognition: Ask user to repeat

### Fallback Mechanisms
- If Member 2 unavailable: Collect touch-tone input
- If Member 3 unavailable: Provide generic response
- If Member 4 unavailable: Store locally and sync later

### Timeout Handling
- Call timeout: 30 seconds for unanswered
- Response timeout: 10 seconds per question
- Total conversation: 10 minutes maximum

## Security Architecture

### Authentication & Authorization
- JWT-based authentication for dashboard
- API key authentication between modules
- Role-based access control (Admin, Viewer)

### Data Protection
- Encrypted database connections
- HTTPS for all API communication
- Secure credential storage (environment variables)
- Call recording consent mechanism

### Webhook Security
- Twilio signature verification
- IP whitelisting
- Request validation

## Scalability Considerations

### Current Design (MVP)
- Single server deployment
- Sequential call handling
- In-memory session storage

### Future Enhancements
- Horizontal scaling with load balancer
- Concurrent call handling (async workers)
- Redis for distributed session management
- Message queue (RabbitMQ/Kafka) for async processing
- Microservice deployment with Docker/Kubernetes

## Database Schema (Shared)

### Core Tables

```sql
-- Calls Table (Member 4 responsibility)
CREATE TABLE calls (
  id UUID PRIMARY KEY,
  phone_number VARCHAR(20),
  category VARCHAR(20),  -- admission, alumni
  status VARCHAR(20),
  started_at TIMESTAMP,
  ended_at TIMESTAMP,
  duration INTEGER,
  transcript TEXT,
  recording_url VARCHAR(500),
  created_at TIMESTAMP DEFAULT NOW()
);

-- Admission Responses (Member 4)
CREATE TABLE admission_responses (
  id UUID PRIMARY KEY,
  call_id UUID REFERENCES calls(id),
  rank INTEGER,
  marks DECIMAL,
  preferred_course VARCHAR(100),
  ...
);

-- Alumni Responses (Member 4)
CREATE TABLE alumni_responses (
  id UUID PRIMARY KEY,
  call_id UUID REFERENCES calls(id),
  employment_status VARCHAR(50),
  organization VARCHAR(200),
  higher_studies BOOLEAN,
  ...
);
```

## Deployment Architecture

### Development Environment
```
Local Machine
├── Backend (Port 8000)
├── Frontend (Port 3000)
├── PostgreSQL (Port 5432)
├── Redis (Port 6379) [Optional]
└── Ngrok (for Twilio webhooks)
```

### Production Environment (Future)
```
Cloud Provider (AWS/Azure/GCP)
├── Load Balancer
├── Application Servers (Auto-scaling)
├── Database (RDS/Cloud SQL)
├── File Storage (S3/Blob Storage) for recordings
└── CDN for frontend
```

## Monitoring & Logging

### Metrics to Track
- Total calls initiated
- Call success rate
- Average call duration
- Failed call reasons
- API response times
- Error rates per module

### Logging Strategy
- Structured JSON logging
- Log levels: DEBUG, INFO, WARNING, ERROR
- Separate logs per module
- Centralized log aggregation (future)

## Development Timeline

### Phase 1: Foundation (Weeks 1-2)
- Project setup
- Database schema
- Basic API structure
- Authentication

### Phase 2: Core Development (Weeks 3-6)
- Member 1: Voice calling + TTS
- Member 2: Speech recognition
- Member 3: Knowledge base
- Member 4: Database APIs

### Phase 3: Integration (Weeks 7-8)
- API integration
- End-to-end testing
- Bug fixes

### Phase 4: Finalization (Weeks 9-10)
- Admin dashboard
- Documentation
- Final testing
- Presentation preparation

---

**Document Version**: 1.0  
**Last Updated**: December 2026  
**Owner**: Team Leader (Member 1)
