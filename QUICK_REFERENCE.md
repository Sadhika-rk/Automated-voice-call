# Quick Reference Guide

## 🚀 Common Commands

### Environment Setup

```powershell
# Setup (one time)
cd d:\Automated_call\Automated-voice-call\backend
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Daily Development

```powershell
# Start your day
cd d:\Automated_call\Automated-voice-call
git checkout feature/your-branch
git pull origin develop
venv\Scripts\activate

# Run the application
cd backend
python main.py

# Or with auto-reload
uvicorn main:app --reload --port 8000
```

### Testing

```powershell
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=app --cov-report=html

# Run specific test
pytest tests/test_voice_service.py::test_function_name -v
```

### Git Workflow

```powershell
# Check status
git status

# Stage changes
git add .

# Commit with message
git commit -m "feat: add new feature"

# Push to your branch
git push origin feature/your-branch

# Update from develop
git checkout develop
git pull origin develop
git checkout feature/your-branch
git merge develop
```

---

## 📡 API Endpoints

### Member 1: Voice Calling (Port 8000)

```bash
# Health check
GET http://localhost:8000/health

# Initiate call
POST http://localhost:8000/api/v1/calls/initiate

# Get call status
GET http://localhost:8000/api/v1/calls/{call_id}

# Get transcript
GET http://localhost:8000/api/v1/calls/{call_id}/transcript

# API Documentation
http://localhost:8000/docs
```

### Member 2: Speech & NLP (Port 8001)

```bash
# Speech recognition
POST http://localhost:8001/api/v1/speech/recognize

# Intent detection
POST http://localhost:8001/api/v1/nlp/intent
```

### Member 3: Knowledge Base (Port 8002)

```bash
# Answer question
POST http://localhost:8002/api/v1/qa/answer

# Check eligibility
POST http://localhost:8002/api/v1/qa/eligibility
```

### Member 4: Database (Port 8003)

```bash
# Store call data
POST http://localhost:8003/api/v1/calls/store

# Get call history
GET http://localhost:8003/api/v1/calls/history
```

---

## 🧪 Testing Examples

### Test Call Initiation

```bash
curl -X POST http://localhost:8000/api/v1/calls/initiate \
  -H "Content-Type: application/json" \
  -d '{
    "phone_number": "+919876543210",
    "category": "admission"
  }'
```

### Test Phone Validation

```bash
curl -X POST "http://localhost:8000/api/v1/voice/validate-phone?phone_number=%2B919876543210"
```

### Get Active Calls

```bash
curl http://localhost:8000/api/v1/calls/active
```

---

## 🔍 Debugging

### Check Logs

```powershell
# View application logs
Get-Content backend/logs/app.log -Tail 50 -Wait
```

### Check Running Processes

```powershell
# Find process on port 8000
netstat -ano | findstr :8000

# Kill process
taskkill /PID <PID> /F
```

### Database

```powershell
# SQLite
sqlite3 backend/voice_automation.db
.tables
.schema calls
SELECT * FROM calls;
.quit

# PostgreSQL
psql -U postgres -d voice_automation_db
\dt
\d calls
SELECT * FROM calls;
\q
```

---

## 📁 Project Structure

```
Automated-voice-call/
├── backend/
│   ├── app/
│   │   ├── config/        # Settings
│   │   ├── routes/        # API endpoints
│   │   ├── services/      # Business logic
│   │   └── utils/         # Helpers
│   ├── tests/             # Test files
│   ├── main.py           # Entry point
│   └── requirements.txt   # Dependencies
├── docs/                  # Documentation
├── scripts/              # Utility scripts
└── .env                  # Your credentials (not in git)
```

---

## 🔑 Environment Variables

```env
# Twilio (Member 1)
TWILIO_ACCOUNT_SID=ACxxxxxxxxxxxxx
TWILIO_AUTH_TOKEN=your_auth_token
TWILIO_PHONE_NUMBER=+1234567890
TWILIO_WEBHOOK_BASE_URL=https://xxxx.ngrok.io

# Member 2 API
SPEECH_NLP_API_URL=http://localhost:8001/api/v1
SPEECH_NLP_API_KEY=member2-api-key

# Member 3 API
KNOWLEDGE_BASE_API_URL=http://localhost:8002/api/v1
KNOWLEDGE_BASE_API_KEY=member3-api-key

# Member 4 API
DATABASE_API_URL=http://localhost:8003/api/v1
DATABASE_API_KEY=member4-api-key

# Database
DATABASE_URL=sqlite:///./voice_automation.db
```

---

## 🐛 Common Errors & Fixes

### Error: `ModuleNotFoundError`

```powershell
# Solution: Activate venv and reinstall
venv\Scripts\activate
pip install -r requirements.txt
```

### Error: `Port already in use`

```powershell
# Solution: Kill the process
netstat -ano | findstr :8000
taskkill /PID <PID> /F
```

### Error: `Twilio credentials invalid`

```powershell
# Solution: Check .env file
# Verify credentials in Twilio console
notepad .env
```

### Error: `Cannot connect to database`

```powershell
# Solution: Check DATABASE_URL
# Or use SQLite for development
DATABASE_URL=sqlite:///./voice_automation.db
```

---

## 📊 Useful Git Commands

```powershell
# View commit history
git log --oneline --graph --all

# Undo last commit (keep changes)
git reset --soft HEAD~1

# Discard local changes
git checkout -- <file>

# Create and switch branch
git checkout -b feature/new-feature

# Delete local branch
git branch -d feature/old-feature

# View remote URL
git remote -v

# Fetch all branches
git fetch --all
```

---

## 🎯 Code Snippets

### Create a New API Endpoint

```python
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

router = APIRouter()

class RequestModel(BaseModel):
    param: str

@router.post("/endpoint")
async def endpoint_name(request: RequestModel):
    """Endpoint description"""
    try:
        # Your logic here
        return {"success": True, "data": result}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Add a New Service Method

```python
class MyService:
    async def method_name(self, param: str) -> dict:
        """
        Method description
        
        Args:
            param: Parameter description
            
        Returns:
            Result dictionary
        """
        try:
            # Implementation
            return result
        except Exception as e:
            logger.error(f"Error: {str(e)}")
            raise
```

### Write a Test

```python
import pytest

def test_feature():
    """Test description"""
    # Arrange
    input_data = "test"
    
    # Act
    result = function(input_data)
    
    # Assert
    assert result == expected_value

@pytest.mark.asyncio
async def test_async_feature():
    """Async test description"""
    result = await async_function()
    assert result is not None
```

---

## 📞 Team Ports

| Member | Module | Port |
|--------|--------|------|
| Member 1 | Voice Calling | 8000 |
| Member 2 | Speech & NLP | 8001 |
| Member 3 | Knowledge Base | 8002 |
| Member 4 | Database | 8003 |
| Frontend | React Dashboard | 3000 |

---

## 🔗 Important URLs

- **API Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health
- **GitHub Repo**: [Your repo URL]
- **Twilio Console**: https://console.twilio.com/

---

## 📚 Documentation Files

1. **README.md** - Project overview
2. **GETTING_STARTED.md** - Setup guide
3. **PROJECT_SUMMARY.md** - Complete summary
4. **CONTRIBUTING.md** - Contribution guidelines
5. **TEAM_CHECKLIST.md** - Task tracking
6. **docs/api_contracts.md** - API specifications
7. **docs/architecture.md** - System design
8. **docs/database_schema.md** - Database structure
9. **QUICK_REFERENCE.md** - This file

---

## 💡 Tips

### Productivity

- Use **Swagger UI** (`/docs`) to test APIs interactively
- Keep terminal split: one for server, one for commands
- Use `pytest -k test_name` to run specific tests
- Commit often with clear messages

### Code Quality

- Run `pytest` before pushing
- Use `black app/` to format code
- Check style with `flake8 app/`
- Write docstrings for all functions

### Debugging

- Add `import pdb; pdb.set_trace()` for breakpoints
- Use `logger.debug()` instead of `print()`
- Check logs in `backend/logs/app.log`
- Test with curl before writing frontend code

---

## 🆘 Get Help

1. **Check documentation** - Look in `docs/` folder
2. **Search issues** - Check GitHub Issues
3. **Ask team** - Post in team chat
4. **Create issue** - If problem persists

---

**Quick reference for Voice Call Automation System**  
**Last Updated**: December 2026
