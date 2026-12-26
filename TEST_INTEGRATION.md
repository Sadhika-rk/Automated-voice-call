# Integration Testing Guide - Member 1 & Member 2

## 🚀 How to Run Both Services

Since Whisper and spaCy models are large (would take time to download), here's how to test the integration without them:

### Option 1: Run Services Separately (Recommended)

#### Terminal 1: Start Member 1 (Voice Calling - Port 8000)

```powershell
# Navigate to backend
cd d:\Automated_call\Automated-voice-call\backend

# Activate virtual environment
.\venv\Scripts\activate

# Run the service
python main.py
```

**You should see**:
```
🚀 Starting Voice Call Automation System
Environment: development
Debug Mode: True
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

#### Terminal 2: Start Member 2 (Speech & NLP - Port 8001)

```powershell
# Navigate to speech_nlp
cd d:\Automated_call\Automated-voice-call\speech_nlp

# Activate virtual environment
.\venv\Scripts\activate

# Install Whisper & spaCy (this will take 5-10 minutes)
pip install openai-whisper spacy
python -m spacy download en_core_web_sm

# Run the service
python main.py
```

**You should see**:
```
Starting Speech Recognition & NLP Service
Environment : development
Whisper model : base (cpu)
spaCy model   : en_core_web_sm
INFO:     Started server process
INFO:     Uvicorn running on http://0.0.0.0:8001
```

---

### Option 2: Quick Test Without AI Models

If you want to test immediately without downloading models:

#### Terminal 1: Member 1

```powershell
cd d:\Automated_call\Automated-voice-call\backend
.\venv\Scripts\activate
python main.py
```

#### Terminal 2: Test APIs

```powershell
# Test Member 1 health
curl http://localhost:8000/health

# Test Member 1 API docs
# Open in browser: http://localhost:8000/docs

# Test call initiation (uses mocks since Member 2 not fully started)
curl -X POST http://localhost:8000/api/v1/calls/initiate `
  -H "Content-Type: application/json" `
  -d '{"phone_number": "+919876543210", "category": "admission"}'
```

---

## 🧪 Integration Testing Checklist

### Step 1: Test Individual Services

**Member 1 Tests**:
```powershell
# Health check
curl http://localhost:8000/health

# API documentation
# Browser: http://localhost:8000/docs

# Active calls
curl http://localhost:8000/api/v1/calls/active
```

**Member 2 Tests** (once running):
```powershell
# Health check
curl http://localhost:8001/health

# API documentation  
# Browser: http://localhost:8001/docs
```

### Step 2: Test Integration

Once BOTH services are running:

```powershell
# Member 1 will now use real Member 2 APIs instead of mocks!

# Initiate a test call
curl -X POST http://localhost:8000/api/v1/calls/initiate `
  -H "Content-Type: application/json" `
  -d '{
    "phone_number": "+919876543210",
    "category": "admission"
  }'

# Check the call status (replace call_id from above response)
curl http://localhost:8000/api/v1/calls/{call_id}
```

---

## 📊 Expected Behavior

### Without Member 2 Running:
- ✅ Member 1 starts successfully
- ✅ APIs work with MOCK responses
- ⚠️ Speech recognition returns sample data

### With Member 2 Running:
- ✅ Member 1 starts successfully
- ✅ Member 2 starts successfully
- ✅ Member 1 connects to real Member 2 APIs
- ✅ Speech recognition uses REAL Whisper AI
- ✅ NLP uses REAL spaCy processing

---

## 🔧 Troubleshooting

### Member 1 won't start

**Check**:
1. Port 8000 not in use: `netstat -ano | findstr :8000`
2. Virtual environment activated
3. `.env` file exists
4. All dependencies installed: `pip install -r requirements.txt`

### Member 2 won't start

**Check**:
1. Port 8001 not in use: `netstat -ano | findstr :8001`
2. Virtual environment activated
3. `.env` file exists
4. Models downloaded:
   ```powershell
   python -c "import whisper; print('Whisper OK')"
   python -c "import spacy; print('spaCy OK')"
   ```

### Integration not working

**Check**:
1. Both services running
2. Check logs in `backend/logs/app.log` and `speech_nlp/logs/speech_nlp.log`
3. Verify ports in `.env` files match (8000, 8001)
4. Test health endpoints individually

---

## 🎯 Quick Start (Minimal Setup)

If you just want to see the services running:

```powershell
# Terminal 1: Member 1
cd d:\Automated_call\Automated-voice-call\backend
.\venv\Scripts\activate
python main.py

# Terminal 2: Browser
# Open http://localhost:8000/docs
# Try the APIs interactively!
```

---

## 📝 What to Test

### Basic Tests:
- [ ] Member 1 starts on port 8000
- [ ] Health endpoint works: `/health`
- [ ] API docs load: `/docs`
- [ ] Can initiate mock call

### Integration Tests (with Member 2):
- [ ] Member 2 starts on port 8001
- [ ] Member 1 connects to Member 2
- [ ] Speech recognition works (real AI)
- [ ] Entity extraction works
- [ ] Intent detection works

### Advanced Tests:
- [ ] Error handling when Member 2 is down
- [ ] Retry logic works
- [ ] Conversation flow continues
- [ ] Data is correctly passed between services

---

## 🎓 For Demonstration

When showing your project:

1. **Start both services** in separate terminals
2. **Show API documentation** at `/docs` 
3. **Make a test call** using Swagger UI
4. **Show the integration** - Member 1 calling Member 2
5. **Show the logs** - real-time processing
6. **Explain the architecture** - microservices approach

---

## 💡 Tips

1. **Logs are your friend**: Check `backend/logs/app.log` for debugging
2. **Use Swagger UI**: Interactive API testing at `/docs`
3. **Mock vs Real**: Member 1 falls back to mocks if Member 2 is down
4. **Port conflicts**: Make sure no other services are using ports 8000-8003
5. **Environment files**: Each service has its own `.env` file

---

## 🚀 Ready to Test?

**Quick Command Summary**:

```powershell
# Terminal 1: Member 1
cd d:\Automated_call\Automated-voice-call\backend
.\venv\Scripts\activate  
python main.py

# Terminal 2: Member 2 (optional - download models first)
cd d:\Automated_call\Automated-voice-call\speech_nlp
.\venv\Scripts\activate
pip install openai-whisper spacy
python -m spacy download en_core_web_sm
python main.py

# Terminal 3: Testing
curl http://localhost:8000/health
curl http://localhost:8001/health
# Open browser: http://localhost:8000/docs
```

---

**Happy Testing!** 🎉

Your integration between Member 1 and Member 2 is ready to run!
