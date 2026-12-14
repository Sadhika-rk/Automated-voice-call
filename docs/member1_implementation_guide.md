# Member 1: Implementation Guide
## Voice Calling Engine & System Integration

### Quick Start

#### 1. Setup Environment

```bash
# Navigate to backend directory
cd backend

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

#### 2. Configure Environment Variables

```bash
# Copy example environment file
cp ../.env.example .env

# Edit .env with your credentials
# Required:
# - TWILIO_ACCOUNT_SID
# - TWILIO_AUTH_TOKEN
# - TWILIO_PHONE_NUMBER
# - TWILIO_WEBHOOK_BASE_URL (use ngrok for local development)
```

#### 3. Setup Ngrok (for local development)

```bash
# Install ngrok: https://ngrok.com/download
# Run ngrok
ngrok http 8000

# Copy the HTTPS URL (e.g., https://xxxx.ngrok.io)
# Update TWILIO_WEBHOOK_BASE_URL in .env
```

#### 4. Run the Application

```bash
# Start the server
python main.py

# Or with uvicorn directly:
uvicorn main:app --reload --port 8000
```

#### 5. Test the API

```bash
# Access Swagger documentation
# Open browser: http://localhost:8000/docs

# Test health check
curl http://localhost:8000/health
```

---

### Module Structure

```
backend/
├── app/
│   ├── config/
│   │   └── settings.py          # Configuration
│   ├── routes/
│   │   ├── call_routes.py       # Call management APIs
│   │   ├── voice_routes.py      # TTS and voice APIs
│   │   └── webhook_routes.py    # Twilio webhooks
│   ├── services/
│   │   ├── voice_service.py     # Twilio integration
│   │   ├── conversation_service.py  # Flow management
│   │   └── integration_service.py   # Member APIs
│   └── utils/
│       ├── exceptions.py        # Custom exceptions
│       └── logger.py            # Logging config
├── tests/
│   ├── test_voice_service.py
│   └── test_conversation_service.py
├── main.py                      # Application entry
└── requirements.txt
```

---

### Core Components

#### 1. Voice Service (`voice_service.py`)
**Responsibility**: Twilio voice calling operations

**Key Methods**:
- `initiate_call()` - Start automated call
- `validate_phone_number()` - Validate phone format
- `generate_twiml_greeting()` - Create greeting TwiML
- `generate_twiml_question()` - Create question TwiML
- `generate_twiml_completion()` - Create completion TwiML

**Example Usage**:
```python
from app.services.voice_service import voice_service

# Initiate a call
result = await voice_service.initiate_call(
    phone_number="+919876543210",
    category="admission",
    call_id="call_abc123"
)

# Generate TwiML
twiml = voice_service.generate_twiml_greeting("admission", "call_abc123")
```

#### 2. Conversation Service (`conversation_service.py`)
**Responsibility**: Manage conversation flow and state

**Key Methods**:
- `create_conversation()` - Initialize new conversation
- `get_conversation()` - Retrieve conversation state
- `process_response()` - Process user response and determine next action
- `get_next_question()` - Get next question in sequence
- `get_conversation_summary()` - Get complete summary

**Example Usage**:
```python
from app.services.conversation_service import conversation_service

# Create conversation
conversation = conversation_service.create_conversation(
    call_id="call_abc123",
    category="admission",
    phone_number="+919876543210"
)

# Process response
next_action = conversation_service.process_response(
    call_id="call_abc123",
    response_text="My rank is 2500",
    entities={"entrance_rank": 2500},
    is_question=False
)
```

#### 3. Integration Service (`integration_service.py`)
**Responsibility**: Communicate with other team members' APIs

**Key Methods**:
- `recognize_speech()` - Call Member 2's speech recognition
- `answer_question()` - Call Member 3's QA system
- `store_call_data()` - Call Member 4's database API

**Example Usage**:
```python
from app.services.integration_service import integration_service

# Recognize speech
result = await integration_service.recognize_speech(
    audio_url="https://api.twilio.com/recordings/xyz",
    call_id="call_abc123",
    context="admission"
)

# Answer question
answer = await integration_service.answer_question(
    question="What is the fee?",
    category="admission"
)
```

---

### API Endpoints

#### Call Management

**POST `/api/v1/calls/initiate`**
Initiate a new automated call

```json
// Request
{
  "phone_number": "+919876543210",
  "category": "admission",
  "metadata": {
    "enquiry_id": "ENQ123"
  }
}

// Response
{
  "success": true,
  "data": {
    "call_id": "call_abc123xyz",
    "status": "initiated",
    "phone_number": "+919876543210",
    "category": "admission"
  }
}
```

**GET `/api/v1/calls/{call_id}`**
Get call status and conversation state

**GET `/api/v1/calls/{call_id}/transcript`**
Get conversation transcript

**GET `/api/v1/calls/active`**
List all active calls

#### Webhooks (Twilio calls these)

**POST `/api/v1/webhooks/voice/handle`**
Main webhook for answered calls

**POST `/api/v1/webhooks/voice/process`**
Process user voice responses

**POST `/api/v1/webhooks/voice/status`**
Call status updates

---

### Conversation Flows

#### Admission Call Flow

```
1. Call initiated
2. Greeting: "Hello! This is ABC College..."
3. Consent: "Press 1 to continue"
4. Question 1: "May I know your name?"
5. Question 2: "What is your entrance rank?"
6. Question 3: "What percentage in 12th?"
7. Question 4: "Which course are you interested in?"
8. [Handle any questions from student]
9. Completion: "Thank you! We will contact you soon."
```

#### Alumni Call Flow

```
1. Call initiated
2. Greeting: "Hello! This is ABC College..."
3. Consent: "Press 1 to continue"
4. Question 1: "May I confirm your name?"
5. Question 2: "Are you currently employed?"
6. Question 3: "Name of your organization?"
7. Question 4: "Pursuing higher studies?"
8. Completion: "Thank you for updating!"
```

---

### Integration with Other Members

#### With Member 2 (Speech Recognition & NLP)

```python
# Send audio for recognition
speech_result = await integration_service.recognize_speech(
    audio_url=recording_url,
    call_id=call_id,
    context="admission"
)

# Extract data
text = speech_result["text"]
entities = speech_result["entities"]
is_question = speech_result["is_question"]
```

#### With Member 3 (Knowledge Base)

```python
# Answer student question
qa_result = await integration_service.answer_question(
    question="What is the fee structure?",
    category="admission",
    context={"course": "Computer Science"}
)

answer = qa_result["answer"]
```

#### With Member 4 (Database)

```python
# Store call data
await integration_service.store_call_data(
    call_id=call_id,
    phone_number=phone_number,
    category="admission",
    status="completed",
    transcript=transcript,
    collected_data=collected_data,
    started_at=started_at,
    ended_at=ended_at,
    duration=duration
)
```

---

### Testing

#### Run Unit Tests

```bash
cd backend
pytest tests/ -v
```

#### Run with Coverage

```bash
pytest tests/ --cov=app --cov-report=html
```

#### Test Individual Components

```bash
# Test voice service
pytest tests/test_voice_service.py -v

# Test conversation service
pytest tests/test_conversation_service.py -v
```

#### Manual API Testing

Use the Swagger UI at `http://localhost:8000/docs` or use curl:

```bash
# Test call initiation
curl -X POST http://localhost:8000/api/v1/calls/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+919876543210",
    "category": "admission"
  }'

# Check active calls
curl http://localhost:8000/api/v1/calls/active
```

---

### Development Workflow

#### Using Mock Services

The integration service includes mock implementations that return sample data when other members' services are unavailable:

```python
# Falls back to mock if API unavailable
speech_result = await integration_service.recognize_speech_mock(
    audio_url=recording_url,
    call_id=call_id,
    context="admission"
)
```

Enable/disable mocks by catching exceptions in webhook handlers.

#### Local Testing Without Twilio

For testing conversation logic without making real calls:

```python
# Create conversation directly
conversation = conversation_service.create_conversation(
    call_id="test_123",
    category="admission",
    phone_number="+919876543210"
)

# Simulate responses
result = conversation_service.process_response(
    call_id="test_123",
    response_text="My rank is 2500",
    entities={"entrance_rank": 2500},
    is_question=False
)
```

---

### Troubleshooting

#### Common Issues

**1. Twilio credentials error**
- Check TWILIO_ACCOUNT_SID and TWILIO_AUTH_TOKEN in `.env`
- Verify they're correct in Twilio console

**2. Webhook not receiving calls**
- Ensure ngrok is running
- Update TWILIO_WEBHOOK_BASE_URL with ngrok HTTPS URL
- Check Twilio webhook configuration

**3. Speech recognition failing**
- Check if Member 2's service is running
- Falls back to mock if unavailable
- Verify SPEECH_NLP_API_URL in `.env`

**4. Import errors**
- Ensure virtual environment is activated
- Run `pip install -r requirements.txt`

---

### Performance Considerations

#### Concurrent Calls

The current implementation handles calls sequentially. For concurrent calls:

1. Use async workers (Celery or similar)
2. Use Redis for distributed session storage
3. Scale horizontally with load balancer

#### Session Storage

Currently uses in-memory dictionary. For production:

```python
# Use Redis
import redis
redis_client = redis.Redis.from_url(settings.REDIS_URL)

# Store conversation state
redis_client.setex(
    f"conversation:{call_id}",
    3600,  # 1 hour TTL
    json.dumps(conversation.to_dict())
)
```

---

### Next Steps

1. ✅ Complete backend implementation
2. ⏳ Coordinate with Member 2 for speech API contract
3. ⏳ Coordinate with Member 3 for QA API contract
4. ⏳ Coordinate with Member 4 for database API contract
5. ⏳ Integration testing with all members
6. ⏳ Frontend dashboard development
7. ⏳ End-to-end testing
8. ⏳ Documentation and presentation

---

### Contact & Coordination

As team leader, maintain regular communication:
- Daily standups
- Weekly integration tests
- Shared API documentation
- Common issue tracking

---

**Last Updated**: December 2026  
**Version**: 1.0.0  
**Author**: Member 1 (Team Leader)
