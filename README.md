# Intelligent Voice Call Automation and Response Management System

## B.Tech Final Year Project.

### Project Overview
An AI-powered voice calling system that automates conversations with prospective students and alumni for educational institutions. The system uses speech recognition, natural language processing, and intelligent question answering to conduct human-like conversations.

### Team Structure

| Member | Role | Module | Branch |
|--------|------|--------|--------|
| Member 1 | Team Leader | Voice Calling & System Integration | `feature/voice-calling` |
| Member 2 | Developer | Speech Recognition & NLP | `feature/speech-nlp` |
| Member 3 | Developer | Knowledge Base & QA | `feature/knowledge-base` |
| Member 4 | Developer | Database & Response Management | `feature/database-management` |

### Technology Stack

#### Backend
- **Framework**: Python FastAPI
- **Database ORM**: SQLAlchemy
- **Voice Provider**: Twilio Programmable Voice
- **Speech Recognition**: Member 2's Module
- **NLP**: Member 2's Module
- **Knowledge Base**: Member 3's Module

#### Frontend
- **Framework**: React 18+ with TypeScript
- **Styling**: Tailwind CSS
- **State Management**: React Context API / Redux Toolkit
- **HTTP Client**: Axios

#### Infrastructure
- **Audio Processing**: FFmpeg (if needed)
- **Environment**: Python 3.9+
- **Package Manager**: pip / poetry

### System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Admin Dashboard (Frontend)               │
│                  React + TypeScript + Tailwind               │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       │ REST API
                       │
┌──────────────────────┴──────────────────────────────────────┐
│              Voice Calling Engine (Member 1)                 │
│         - Call Initiation & Management                       │
│         - Text-to-Speech (TTS)                              │
│         - Conversation Flow Controller                       │
│         - Admission & Alumni Workflows                       │
└───┬─────────────┬────────────────┬──────────────────┬──────┘
    │             │                │                  │
    │             │                │                  │
    v             v                v                  v
┌───────────┐ ┌──────────────┐ ┌────────────────┐ ┌──────────────┐
│  Twilio   │ │   Member 2   │ │   Member 3     │ │   Member 4   │
│  Voice    │ │  Speech-to-  │ │  Knowledge     │ │  Database &  │
│  API      │ │  Text & NLP  │ │  Base & QA     │ │  Response    │
└───────────┘ └──────────────┘ └────────────────┘ └──────────────┘
```

### Key Features

#### 1. Automated Outbound Calling
- Initiate calls to prospective students and alumni
- Phone number validation
- Call status tracking (answered, unanswered, busy, failed)
- Duplicate prevention

#### 2. Intelligent Conversation Management
- Two-way voice conversations
- Dynamic question sequencing
- Context-aware responses
- Natural language understanding

#### 3. Admission Call Workflow
- Collect entrance examination rank
- Gather academic marks
- Identify preferred course
- Answer admission-related questions
- Provide eligibility information

#### 4. Alumni Call Workflow
- Verify alumni identity
- Collect employment status
- Gather organization details
- Track higher education pursuits
- Update professional information

#### 5. Real-time Question Answering
- Answer student queries during calls
- Retrieve information from knowledge base
- Provide fee structure, scholarships, facilities info

#### 6. Call Recording & Transcripts
- Record calls (with consent)
- Generate conversation transcripts
- Store for review and analysis

### Project Structure

```
voice-automation-system/
├── backend/
│   ├── app/
│   │   ├── routes/          # API endpoints
│   │   ├── services/        # Business logic
│   │   ├── webhooks/        # Provider webhooks
│   │   ├── models/          # Database models (shared)
│   │   ├── schemas/         # Pydantic schemas
│   │   ├── utils/           # Helper functions
│   │   └── config/          # Configuration
│   ├── tests/
│   ├── alembic/             # Database migrations
│   ├── requirements.txt
│   └── main.py
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── hooks/
│   │   ├── types/
│   │   └── utils/
│   ├── public/
│   ├── package.json
│   └── tsconfig.json
├── docs/
│   ├── architecture.md
│   ├── api_contracts.md
│   ├── database_schema.md
│   └── deployment.md
├── scripts/
├── .env.example
├── .gitignore
└── README.md
```

## Getting Started

### Prerequisites
- Python 3.9+
- Node.js 18+
- PostgreSQL 13+ (or your preferred database)
- Twilio Account (for voice calling)
- Git

### Backend Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd Automated-voice-call
   ```

2. **Create and activate virtual environment**
   ```bash
   cd backend
   python -m venv venv
   
   # Windows
   venv\Scripts\activate
   
   # Linux/Mac
   source venv/bin/activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp ../.env.example .env
   # Edit .env with your credentials
   ```

5. **Run database migrations**
   ```bash
   alembic upgrade head
   ```

6. **Start the development server**
   ```bash
   uvicorn main:app --reload --port 8000
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment**
   ```bash
   cp .env.example .env.local
   # Edit with API endpoint
   ```

4. **Start development server**
   ```bash
   npm run dev
   ```

## API Documentation

Once the backend is running, access:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Development Workflow

### Git Branching Strategy

```
main (production-ready code)
└── develop (integration branch)
    ├── feature/voice-calling (Member 1)
    ├── feature/speech-nlp (Member 2)
    ├── feature/knowledge-base (Member 3)
    └── feature/database-management (Member 4)
```

### Development Process

1. **Create feature branch from develop**
   ```bash
   git checkout develop
   git pull origin develop
   git checkout -b feature/your-module-name
   ```

2. **Develop and test locally**
   ```bash
   # Make changes
   # Write tests
   # Run tests
   ```

3. **Commit changes**
   ```bash
   git add .
   git commit -m "feat: descriptive commit message"
   ```

4. **Push to remote**
   ```bash
   git push origin feature/your-module-name
   ```

5. **Create Pull Request**
   - Target: `develop` branch
   - Request review from team leader
   - Address review comments
   - Merge after approval

### Commit Message Convention

Follow conventional commits:
- `feat:` - New feature
- `fix:` - Bug fix
- `docs:` - Documentation changes
- `test:` - Adding tests
- `refactor:` - Code refactoring
- `style:` - Code style changes
- `chore:` - Build/config changes

## API Integration Contracts

### Member 2: Speech Recognition & NLP

**Endpoint**: `POST /api/v1/speech/recognize`

**Request**:
```json
{
  "audio_url": "string",
  "call_id": "string",
  "context": "admission|alumni"
}
```

**Response**:
```json
{
  "text": "My entrance rank is 2500",
  "intent": "provide_rank",
  "entities": {
    "entrance_rank": 2500
  },
  "confidence": 0.95
}
```

### Member 3: Knowledge Base & QA

**Endpoint**: `POST /api/v1/qa/answer`

**Request**:
```json
{
  "question": "What is the fee structure?",
  "category": "admission",
  "course": "Computer Science"
}
```

**Response**:
```json
{
  "answer": "The fee structure for Computer Science is...",
  "confidence": 0.92,
  "sources": ["prospectus_2024.pdf"]
}
```

### Member 4: Database & Response Management

**Endpoint**: `POST /api/v1/calls/store`

**Request**:
```json
{
  "call_id": "string",
  "recipient": "string",
  "category": "admission|alumni",
  "status": "completed",
  "transcript": "string",
  "collected_data": {}
}
```

## Testing

### Backend Tests
```bash
cd backend
pytest tests/ -v --cov=app
```

### Frontend Tests
```bash
cd frontend
npm test
npm run test:coverage
```

## Security Considerations

- Never commit `.env` files or API credentials
- Use environment variables for all secrets
- Implement proper authentication and authorization
- Validate all user inputs
- Secure webhook endpoints with signature verification
- Follow GDPR/data protection guidelines for call recordings
- Obtain consent before recording calls

## Deployment

Deployment instructions will be added in `docs/deployment.md` as we finalize the production setup.

## Troubleshooting

### Common Issues

1. **Port already in use**
   ```bash
   # Windows: Find and kill process
   netstat -ano | findstr :8000
   taskkill /PID <PID> /F
   ```

2. **Database connection error**
   - Check PostgreSQL is running
   - Verify credentials in `.env`
   - Ensure database exists

3. **Twilio webhook not receiving calls**
   - Use ngrok for local development
   - Verify webhook URL in Twilio console

## Contributing

1. Follow the coding standards defined in `docs/coding_standards.md`
2. Write unit tests for new features
3. Update documentation for API changes
4. Request code review before merging

## License

This project is developed as a B.Tech final year project. All rights reserved.

## Contact

- **Team Leader (Member 1)**: [Your Email]
- **Project Guide**: [Guide Name and Email]
- **Institution**: [College Name]

## Acknowledgments

- Twilio for voice API
- FastAPI community
- React community
- All open-source contributors

---

**Last Updated**: December 2026
**Version**: 1.0.0
