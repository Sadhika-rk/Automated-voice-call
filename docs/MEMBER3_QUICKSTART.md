# Member 3 Quick Start - 30 Minutes to Running Service

## 🚀 TL;DR - What You're Building

A **Knowledge Base API** that:
- Stores FAQs
- Searches using AI vector embeddings
- Returns relevant answers to voice call queries
- Runs on port **8002**

---

## ⚡ Quick Setup (Copy-Paste This)

### Step 1: Create Directory (1 minute)
```powershell
cd d:\Automated_call\Automated-voice-call
git checkout -b feature/member3-knowledge-base
mkdir knowledge_base
cd knowledge_base
mkdir app, app\routes, app\services, data, tests
New-Item -ItemType File app\__init__.py
New-Item -ItemType File app\routes\__init__.py
New-Item -ItemType File app\services\__init__.py
```

### Step 2: Create requirements.txt (30 seconds)
```powershell
@"
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-dotenv==1.0.0
pydantic==2.5.0
pydantic-settings==2.1.0
chromadb==0.4.18
sentence-transformers==2.2.2
numpy==1.24.3
httpx==0.25.2
"@ | Out-File -Encoding UTF8 requirements.txt
```

### Step 3: Install Dependencies (5 minutes)
```powershell
pip install -r requirements.txt
```

### Step 4: Create .env (30 seconds)
```powershell
@"
SERVICE_PORT=8002
VECTOR_STORE_PATH=./data/vector_store
EMBEDDING_MODEL=all-MiniLM-L6-v2
"@ | Out-File -Encoding UTF8 .env
```

### Step 5: Create main.py (30 seconds)
```powershell
@"
import uvicorn
from app.main import app

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002, reload=True)
"@ | Out-File -Encoding UTF8 main.py
```

### Step 6: Create app/config.py (1 minute)
```powershell
@"
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    SERVICE_PORT: int = 8002
    VECTOR_STORE_PATH: str = "./data/vector_store"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    
    class Config:
        env_file = ".env"

settings = Settings()
"@ | Out-File -Encoding UTF8 app\config.py
```

### Step 7: Create app/main.py (2 minutes)
```powershell
@"
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routes import query_routes, health_routes

app = FastAPI(title="Knowledge Base Service", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(health_routes.router, tags=["Health"])
app.include_router(query_routes.router, prefix="/api/v1/knowledge", tags=["Query"])

@app.get("/")
async def root():
    return {"service": "knowledge-base", "status": "running"}
"@ | Out-File -Encoding UTF8 app\main.py
```

### Step 8: Create Health Check (1 minute)
```powershell
@"
from fastapi import APIRouter
from datetime import datetime

router = APIRouter()

@router.get("/health")
async def health_check():
    return {
        "success": True,
        "status": "healthy",
        "service": "knowledge-base-service",
        "timestamp": datetime.utcnow().isoformat()
    }
"@ | Out-File -Encoding UTF8 app\routes\health_routes.py
```

### Step 9: Create Vector Service (5 minutes)
See `MEMBER3_GUIDE.md` Step 8 for full code.

Quick version:
```powershell
# Copy the VectorService class from MEMBER3_GUIDE.md
# Save to app\services\vector_service.py
```

### Step 10: Create Query Routes (5 minutes)
See `MEMBER3_GUIDE.md` Step 9 for full code.

Quick version:
```powershell
# Copy the query_routes.py code from MEMBER3_GUIDE.md
# Save to app\routes\query_routes.py
```

### Step 11: Run It! (10 seconds)
```powershell
python main.py
```

**You should see:**
```
INFO:     Uvicorn running on http://0.0.0.0:8002
INFO:     Application startup complete.
```

### Step 12: Test It (30 seconds)
```powershell
# Health check
Invoke-RestMethod -Uri "http://localhost:8002/health"
```

**Expected output:**
```json
{
  "success": true,
  "status": "healthy",
  "service": "knowledge-base-service"
}
```

---

## 🎯 Minimum Viable Product (MVP)

You need just **2 endpoints** to start:

### 1. Health Check ✅
```
GET /health
```

### 2. Query Endpoint ✅
```
POST /api/v1/knowledge/query
```

That's it! Everything else is optional for now.

---

## 📝 Minimal Code (If Short on Time)

If you need to deliver FAST, here's the absolute minimum:

### Full minimal main.py:
```python
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Knowledge Base")

@app.get("/health")
async def health():
    return {"success": True, "status": "healthy", "service": "knowledge-base-service"}

class QueryRequest(BaseModel):
    query: str

@app.post("/api/v1/knowledge/query")
async def query(req: QueryRequest):
    # Hardcoded responses for demo
    responses = {
        "hours": "Our business hours are Monday to Friday, 9 AM to 6 PM IST.",
        "track": "You can track your order in the My Orders section.",
        "refund": "We offer a 30-day money-back guarantee."
    }
    
    # Simple keyword matching
    answer = "I don't have information about that."
    for keyword, response in responses.items():
        if keyword in req.query.lower():
            answer = response
            break
    
    return {
        "success": True,
        "data": {
            "answer": answer,
            "confidence": 0.8,
            "sources": []
        }
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
```

**This works but is NOT recommended for final submission!**

---

## 🧪 Testing Checklist

```powershell
# 1. Service running?
Get-Process python

# 2. Health check?
Invoke-RestMethod -Uri "http://localhost:8002/health"

# 3. Query endpoint?
$body = @{query = "What are your business hours?"} | ConvertTo-Json
Invoke-RestMethod -Uri "http://localhost:8002/api/v1/knowledge/query" -Method Post -Body $body -ContentType "application/json"

# 4. API docs?
start http://localhost:8002/docs
```

---

## 🔧 Common Issues & Fixes

### Issue: "Module not found"
```powershell
# Solution: Check __init__.py files exist
New-Item -ItemType File app\__init__.py
New-Item -ItemType File app\routes\__init__.py
New-Item -ItemType File app\services\__init__.py
```

### Issue: "Port 8002 already in use"
```powershell
# Solution: Kill the process
Get-Process python | Where-Object {$_.Path -like "*python*"} | Stop-Process -Force
```

### Issue: "ChromaDB error"
```powershell
# Solution: Create directory
mkdir data\vector_store -Force
```

### Issue: "Sentence transformers download slow"
**This is NORMAL.** First run downloads the model (~90MB). Takes 5-10 minutes.

---

## 📦 What to Submit (Pull Request)

Minimum files needed:
```
knowledge_base/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── health_routes.py
│   │   └── query_routes.py
│   └── services/
│       ├── __init__.py
│       └── vector_service.py
├── data/
│   └── faqs.json
├── .env.example
├── requirements.txt
├── main.py
└── README.md
```

---

## 🚀 Push to GitHub

```powershell
# From knowledge_base directory
cd d:\Automated_call\Automated-voice-call

# Add files
git add knowledge_base/

# Commit
git commit -m "feat: Add Member 3 Knowledge Base module with vector search"

# Push
git push origin feature/member3-knowledge-base

# Create Pull Request on GitHub
# Go to: https://github.com/Sadhika-rk/Automated-voice-call/pulls
# Click "New Pull Request"
# Select your branch: feature/member3-knowledge-base
# Add description: "Member 3: Knowledge Base Management System"
# Click "Create Pull Request"
```

---

## ✅ Done!

Once your PR is merged:
1. Member 1 will integrate with your API
2. Voice calls will get answers from your knowledge base
3. Project will be 75% complete!

---

**Time to Complete:** 30-60 minutes (excluding model download)  
**Difficulty:** Easy-Medium  
**Help:** See `MEMBER3_GUIDE.md` for detailed explanations

**You got this! 💪**
