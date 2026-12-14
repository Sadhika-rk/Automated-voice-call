# Getting Started - Voice Call Automation System

## For All Team Members

This guide will help you get started with the Voice Call Automation project.

---

## Prerequisites

### Required Software
- **Python 3.9+**: [Download](https://www.python.org/downloads/)
- **Node.js 18+**: [Download](https://nodejs.org/) (for frontend)
- **Git**: [Download](https://git-scm.com/)
- **PostgreSQL**: [Download](https://www.postgresql.org/download/) (or use SQLite for development)
- **Twilio Account**: [Sign up](https://www.twilio.com/try-twilio) (for Member 1)
- **Code Editor**: VS Code, PyCharm, or your preference

### Optional
- **ngrok**: [Download](https://ngrok.com/) (for local webhook testing)
- **Redis**: [Download](https://redis.io/download) (for production session management)

---

## Initial Setup (All Members)

### 1. Clone the Repository

```bash
git clone <repository-url>
cd Automated-voice-call
```

### 2. Create Your Feature Branch

```bash
# Checkout develop branch
git checkout develop

# Create your feature branch
# Member 1:
git checkout -b feature/voice-calling

# Member 2:
git checkout -b feature/speech-nlp

# Member 3:
git checkout -b feature/knowledge-base

# Member 4:
git checkout -b feature/database-management
```

### 3. Set Up Environment

```bash
# Copy environment template
copy .env.example .env

# Edit .env with your settings
notepad .env  # or use your editor
```

---

## Backend Setup (Python/FastAPI)

### 1. Navigate to Backend

```bash
cd backend
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
# Windows:
venv\Scripts\activate

# Your prompt should now show (venv)
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Verify Installation

```bash
python --version
pip list
```

### 5. Run the Application

```bash
# Run with Python
python main.py

# Or with uvicorn
uvicorn main:app --reload --port 8000
```

### 6. Test the API

Open your browser and visit:
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/health

---

## Member-Specific Setup

### Member 1: Voice Calling Engine

#### Additional Requirements
1. **Twilio Account Setup**
   - Sign up at https://www.twilio.com/try-twilio
   - Get your Account SID and Auth Token from the console
   - Purchase a phone number (or use trial number)

2. **Install ngrok**
   ```bash
   # Download from https://ngrok.com/
   # Extract and add to PATH
   
   # Run ngrok
   ngrok http 8000
   
   # Copy the HTTPS URL (e.g., https://xxxx.ngrok.io)
   ```

3. **Configure Twilio Webhooks**
   - Go to Twilio Console > Phone Numbers > Active Numbers
   - Select your number
   - Under "Voice & Fax", set:
     - A CALL COMES IN: Webhook - `https://xxxx.ngrok.io/api/v1/webhooks/voice/handle`
     - METHOD: HTTP POST

4. **Update .env**
   ```env
   TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxx
   TWILIO_AUTH_TOKEN=your_auth_token
   TWILIO_PHONE_NUMBER=+1234567890
   TWILIO_WEBHOOK_BASE_URL=https://xxxx.ngrok.io
   ```

5. **Test Call Initiation**
   ```bash
   curl -X POST http://localhost:8000/api/v1/calls/initiate \
     -H "Content-Type: application/json" \
     -d '{
       "phone_number": "+919876543210",
       "category": "admission"
     }'
   ```

---

### Member 2: Speech Recognition & NLP

#### Your API Endpoints to Implement

```
POST /api/v1/speech/recognize
POST /api/v1/nlp/intent
POST /api/v1/nlp/entities
```

#### Port Configuration
Run your service on **port 8001**:
```bash
uvicorn main:app --reload --port 8001
```

#### Update .env
```env
SPEECH_NLP_API_URL=http://localhost:8001/api/v1
SPEECH_NLP_API_KEY=your-api-key
```

#### Test Your API
```bash
# Test speech recognition
curl -X POST http://localhost:8001/api/v1/speech/recognize \
  -H "Content-Type: application/json" \
  -d '{
    "audio_url": "https://example.com/audio.wav",
    "call_id": "test_123",
    "context": "admission"
  }'
```

---

### Member 3: Knowledge Base & QA

#### Your API Endpoints to Implement

```
POST /api/v1/qa/answer
POST /api/v1/qa/eligibility
GET  /api/v1/qa/courses/{course_name}
POST /api/v1/qa/search
```

#### Port Configuration
Run your service on **port 8002**:
```bash
uvicorn main:app --reload --port 8002
```

#### Update .env
```env
KNOWLEDGE_BASE_API_URL=http://localhost:8002/api/v1
KNOWLEDGE_BASE_API_KEY=your-api-key
```

#### Sample Data to Prepare
- Fee structure for all courses
- Scholarship information
- Eligibility criteria
- Hostel and facilities info
- Placement statistics

---

### Member 4: Database & Response Management

#### Your API Endpoints to Implement

```
POST   /api/v1/calls/store
POST   /api/v1/responses/admission
POST   /api/v1/responses/alumni
GET    /api/v1/calls/history
PATCH  /api/v1/calls/{call_id}/status
GET    /api/v1/dashboard/stats
```

#### Port Configuration
Run your service on **port 8003**:
```bash
uvicorn main:app --reload --port 8003
```

#### Database Setup
```bash
# Create database
createdb voice_automation_db

# Or use SQLite for development
# DATABASE_URL=sqlite:///./voice_automation.db

# Run migrations
alembic upgrade head
```

#### Update .env
```env
DATABASE_API_URL=http://localhost:8003/api/v1
DATABASE_API_KEY=your-api-key
DATABASE_URL=postgresql://user:password@localhost:5432/voice_automation_db
```

---

## Frontend Setup (React + TypeScript)

### 1. Navigate to Frontend

```bash
cd frontend
```

### 2. Install Dependencies

```bash
npm install
```

### 3. Configure Environment

```bash
# Copy environment file
copy .env.example .env.local

# Edit with backend URL
REACT_APP_API_URL=http://localhost:8000/api/v1
```

### 4. Run Development Server

```bash
npm run dev
```

### 5. Access Dashboard

Open browser: http://localhost:3000

---

## Running All Services

### Option 1: Manual (Separate Terminals)

```bash
# Terminal 1: Member 1 (Voice Calling)
cd backend
venv\Scripts\activate
python main.py

# Terminal 2: Member 2 (Speech NLP)
cd member2-module
venv\Scripts\activate
uvicorn main:app --reload --port 8001

# Terminal 3: Member 3 (Knowledge Base)
cd member3-module
venv\Scripts\activate
uvicorn main:app --reload --port 8002

# Terminal 4: Member 4 (Database)
cd member4-module
venv\Scripts\activate
uvicorn main:app --reload --port 8003

# Terminal 5: Frontend
cd frontend
npm run dev

# Terminal 6: ngrok (if using Twilio)
ngrok http 8000
```

### Option 2: Using Scripts (Future Enhancement)

```bash
# Start all services
.\scripts\start-all.ps1

# Stop all services
.\scripts\stop-all.ps1
```

---

## Testing Your Setup

### 1. Check All Services are Running

```bash
# Member 1
curl http://localhost:8000/health

# Member 2
curl http://localhost:8001/health

# Member 3
curl http://localhost:8002/health

# Member 4
curl http://localhost:8003/health

# Frontend
# Open http://localhost:3000
```

### 2. Test End-to-End Flow

1. **Initiate a test call** (Member 1)
2. **Process speech** (Member 2)
3. **Answer questions** (Member 3)
4. **Store data** (Member 4)
5. **View in dashboard** (Frontend)

---

## Common Issues & Solutions

### Issue: "Port already in use"

```bash
# Windows: Find and kill process
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Issue: "Module not found"

```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
```

### Issue: "Database connection failed"

```bash
# Check PostgreSQL is running
# Verify DATABASE_URL in .env
# Try SQLite for development
DATABASE_URL=sqlite:///./voice_automation.db
```

### Issue: "Twilio webhook not working"

```bash
# Check ngrok is running
# Verify webhook URL in Twilio console
# Check TWILIO_WEBHOOK_BASE_URL in .env
```

### Issue: "CORS errors in frontend"

```bash
# Check CORS_ORIGINS in backend .env
CORS_ORIGINS=http://localhost:3000,http://localhost:3001
```

---

## Git Workflow

### Daily Workflow

```bash
# Start of day
git checkout feature/your-module
git pull origin develop

# After making changes
git add .
git commit -m "feat: descriptive message"
git push origin feature/your-module

# When feature is complete
# Create Pull Request on GitHub
# Target: develop branch
# Request review from team leader
```

### Commit Message Format

```
feat: Add speech recognition endpoint
fix: Fix phone number validation
docs: Update API documentation
test: Add unit tests for conversation service
refactor: Improve error handling
```

---

## Development Best Practices

### 1. Code Organization
- Keep functions small and focused
- Use meaningful variable names
- Add docstrings to all functions
- Follow PEP 8 (Python) or ESLint rules (JavaScript)

### 2. Testing
- Write tests for new features
- Run tests before committing
- Aim for >80% code coverage

### 3. Documentation
- Update API docs when adding endpoints
- Comment complex logic
- Keep README up to date

### 4. Communication
- Daily standup messages in team chat
- Update task status in project board
- Ask questions early, don't get blocked

---

## Useful Commands

### Python/FastAPI

```bash
# Run tests
pytest tests/ -v

# Check code style
flake8 app/

# Format code
black app/

# Generate requirements
pip freeze > requirements.txt
```

### Git

```bash
# Check status
git status

# View commit history
git log --oneline

# Create branch
git checkout -b feature/new-feature

# Merge develop into your branch
git merge develop

# Discard local changes
git checkout -- <file>
```

### Database

```bash
# Create migration
alembic revision --autogenerate -m "description"

# Apply migrations
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

---

## Resources

### Documentation
- FastAPI: https://fastapi.tiangolo.com/
- Twilio: https://www.twilio.com/docs/voice
- React: https://react.dev/
- SQLAlchemy: https://docs.sqlalchemy.org/

### Team Resources
- API Contracts: `docs/api_contracts.md`
- Architecture: `docs/architecture.md`
- Member 1 Guide: `docs/member1_implementation_guide.md`

---

## Need Help?

1. **Check documentation** in `docs/` folder
2. **Ask team leader** (Member 1)
3. **Team chat** for quick questions
4. **Create GitHub issue** for bugs
5. **Schedule meeting** for complex discussions

---

## Project Timeline

- **Week 1-2**: Setup, individual module development
- **Week 3-4**: Core feature implementation
- **Week 5-6**: Integration between modules
- **Week 7-8**: Testing and bug fixes
- **Week 9-10**: Documentation and presentation prep

---

**Good luck with the project!** 🚀

**Last Updated**: December 2026
