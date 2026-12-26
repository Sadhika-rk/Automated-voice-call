# Member 3 Implementation Guide - Knowledge Base Management

**Module:** Knowledge Base Management  
**Port:** 8002  
**Status:** 🔄 In Development  
**Integration:** Member 1 (Voice Engine) will call your APIs

---

## 🎯 Your Responsibilities

As Member 3, you are responsible for building the **Knowledge Base Management System** that:

1. **Stores and manages FAQ content** for voice call responses
2. **Retrieves relevant answers** based on user queries
3. **Provides context-aware responses** using vector search
4. **Manages multiple knowledge domains** (products, services, policies, etc.)
5. **Integrates with Member 1** to provide real-time answers during calls

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│  Member 1: Voice Engine (Port 8000) ✅ RUNNING         │
│  - Receives call from user                              │
│  - Sends audio to Member 2 for transcription            │
└────────────────────┬────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────┐
│  Member 2: Speech & NLP (Port 8001) ✅ CODE READY      │
│  - Converts speech to text                              │
│  - Extracts intent and entities                         │
└────────────────────┬────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────┐
│  Member 3: Knowledge Base (Port 8002) 🔄 YOU BUILD THIS│
│  - Receives user query                                  │
│  - Searches knowledge base                              │
│  - Returns relevant answer                              │
└────────────────────┬────────────────────────────────────┘
                     │
                     ↓
┌─────────────────────────────────────────────────────────┐
│  Member 4: Database (Port 8003) ⏳ WAITING             │
│  - Logs the conversation                                │
│  - Stores analytics                                     │
└─────────────────────────────────────────────────────────┘
```

---

## 📁 Directory Structure to Create

```
knowledge_base/                    # Your main directory
├── app/
│   ├── __init__.py
│   ├── main.py                   # FastAPI application
│   ├── config.py                 # Configuration
│   │
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── query_routes.py       # Query endpoints
│   │   ├── admin_routes.py       # Admin endpoints
│   │   └── health_routes.py      # Health check
│   │
│   ├── services/
│   │   ├── __init__.py
│   │   ├── vector_service.py     # Vector search
│   │   ├── knowledge_service.py  # KB management
│   │   └── retrieval_service.py  # Context retrieval
│   │
│   ├── models/
│   │   ├── __init__.py
│   │   ├── knowledge.py          # Knowledge entry model
│   │   └── query.py              # Query models
│   │
│   └── utils/
│       ├── __init__.py
│       ├── embedding.py          # Text embeddings
│       └── similarity.py         # Similarity scoring
│
├── data/
│   ├── faqs.json                 # Sample FAQ data
│   └── vector_store/             # Vector database files
│
├── tests/
│   ├── __init__.py
│   ├── test_query.py
│   └── test_knowledge.py
│
├── .env.example
├── .env
├── requirements.txt
├── main.py                       # Entry point
└── README.md
```

---

## 🔌 API Endpoints You Must Implement

### 1. Health Check (Required for Integration)
```
GET /health
```
**Response:**
```json
{
  "success": true,
  "status": "healthy",
  "service": "knowledge-base-service",
  "timestamp": "2024-12-18T10:30:00Z",
  "version": "1.0.0"
}
```

### 2. Query Knowledge Base (Primary Endpoint)
```
POST /api/v1/knowledge/query
```
**Request:**
```json
{
  "query": "What are your business hours?",
  "intent": "business_hours",
  "context": {
    "call_id": "call_abc123",
    "user_id": "user_xyz"
  },
  "top_k": 3
}
```
**Response:**
```json
{
  "success": true,
  "data": {
    "answer": "Our business hours are Monday to Friday, 9 AM to 6 PM IST.",
    "confidence": 0.95,
    "sources": [
      {
        "id": "faq_001",
        "content": "Business hours: Mon-Fri 9AM-6PM IST",
        "similarity": 0.95,
        "category": "general_info"
      }
    ],
    "suggestions": [
      "Would you like to know about weekend availability?",
      "Do you need emergency contact information?"
    ]
  }
}
```

### 3. Add Knowledge Entry (Admin)
```
POST /api/v1/knowledge/entries
```
**Request:**
```json
{
  "question": "What are your business hours?",
  "answer": "Our business hours are Monday to Friday, 9 AM to 6 PM IST.",
  "category": "general_info",
  "keywords": ["hours", "timing", "schedule"],
  "priority": "high"
}
```

### 4. Update Knowledge Entry
```
PUT /api/v1/knowledge/entries/{entry_id}
```

### 5. Delete Knowledge Entry
```
DELETE /api/v1/knowledge/entries/{entry_id}
```

### 6. List All Entries
```
GET /api/v1/knowledge/entries
```

### 7. Search by Category
```
GET /api/v1/knowledge/categories/{category_name}
```

### 8. Get Statistics
```
GET /api/v1/knowledge/stats
```

---

## 🛠️ Technology Stack (Recommended)

### Core Framework:
- **FastAPI** (same as Member 1 & 2 - for consistency)
- **Python 3.10+**

### Vector Database (Choose ONE):
1. **ChromaDB** (Recommended - Easy to use)
   ```bash
   pip install chromadb
   ```

2. **FAISS** (Facebook AI Similarity Search)
   ```bash
   pip install faiss-cpu
   ```

3. **Qdrant** (More advanced)
   ```bash
   pip install qdrant-client
   ```

### Embeddings (Choose ONE):
1. **Sentence Transformers** (Recommended - Offline)
   ```bash
   pip install sentence-transformers
   ```
   Model: `all-MiniLM-L6-v2` (lightweight, fast)

2. **OpenAI Embeddings** (Requires API key)
   ```bash
   pip install openai
   ```

### Additional Libraries:
```bash
pip install fastapi uvicorn python-dotenv pydantic numpy scikit-learn
```

---

## 📝 Step-by-Step Implementation

### Step 1: Create Project Structure
```powershell
# Navigate to repository root
cd d:\Automated_call\Automated-voice-call

# Create your directory
mkdir knowledge_base
cd knowledge_base

# Create subdirectories
mkdir app, app\routes, app\services, app\models, app\utils, data, tests
```

### Step 2: Create requirements.txt
```text
fastapi==0.104.1
uvicorn[standard]==0.24.0
python-dotenv==1.0.0
pydantic==2.5.0
pydantic-settings==2.1.0

# Vector Database
chromadb==0.4.18
sentence-transformers==2.2.2

# Utilities
numpy==1.24.3
scikit-learn==1.3.2
httpx==0.25.2
```

### Step 3: Create .env File
```env
# Service Configuration
SERVICE_NAME=knowledge-base-service
SERVICE_VERSION=1.0.0
SERVICE_PORT=8002
ENVIRONMENT=development

# Member 1 Integration
MEMBER1_URL=http://localhost:8000
MEMBER4_URL=http://localhost:8003

# Vector Database
VECTOR_STORE_PATH=./data/vector_store
EMBEDDING_MODEL=all-MiniLM-L6-v2

# Knowledge Base
DEFAULT_TOP_K=3
SIMILARITY_THRESHOLD=0.7
```

### Step 4: Create main.py (Entry Point)
```python
# knowledge_base/main.py
import uvicorn
from app.main import app
from app.config import settings

if __name__ == "__main__":
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=settings.SERVICE_PORT,
        reload=True
    )
```

### Step 5: Create app/config.py
```python
# knowledge_base/app/config.py
from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    # Service
    SERVICE_NAME: str = "knowledge-base-service"
    SERVICE_VERSION: str = "1.0.0"
    SERVICE_PORT: int = 8002
    ENVIRONMENT: str = "development"
    
    # Integration
    MEMBER1_URL: str = "http://localhost:8000"
    MEMBER4_URL: str = "http://localhost:8003"
    
    # Vector Database
    VECTOR_STORE_PATH: str = "./data/vector_store"
    EMBEDDING_MODEL: str = "all-MiniLM-L6-v2"
    
    # Knowledge Base
    DEFAULT_TOP_K: int = 3
    SIMILARITY_THRESHOLD: float = 0.7
    
    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()
```

### Step 6: Create app/main.py (FastAPI App)
```python
# knowledge_base/app/main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import settings
from app.routes import query_routes, admin_routes, health_routes

app = FastAPI(
    title="Knowledge Base Service",
    description="Intelligent knowledge base management for voice automation",
    version=settings.SERVICE_VERSION
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(health_routes.router, tags=["Health"])
app.include_router(query_routes.router, prefix="/api/v1/knowledge", tags=["Query"])
app.include_router(admin_routes.router, prefix="/api/v1/knowledge", tags=["Admin"])

@app.get("/")
async def root():
    return {
        "service": settings.SERVICE_NAME,
        "version": settings.SERVICE_VERSION,
        "status": "running"
    }
```

### Step 7: Create Health Check Route
```python
# knowledge_base/app/routes/health_routes.py
from fastapi import APIRouter
from datetime import datetime
from app.config import settings

router = APIRouter()

@router.get("/health")
async def health_check():
    return {
        "success": True,
        "status": "healthy",
        "service": settings.SERVICE_NAME,
        "timestamp": datetime.utcnow().isoformat(),
        "version": settings.SERVICE_VERSION
    }
```

### Step 8: Create Vector Service (Core Logic)
```python
# knowledge_base/app/services/vector_service.py
import chromadb
from chromadb.config import Settings as ChromaSettings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any
from app.config import settings
import os

class VectorService:
    def __init__(self):
        # Initialize ChromaDB
        os.makedirs(settings.VECTOR_STORE_PATH, exist_ok=True)
        self.client = chromadb.PersistentClient(
            path=settings.VECTOR_STORE_PATH,
            settings=ChromaSettings(anonymized_telemetry=False)
        )
        
        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name="knowledge_base",
            metadata={"description": "FAQ and knowledge entries"}
        )
        
        # Initialize embedding model
        self.model = SentenceTransformer(settings.EMBEDDING_MODEL)
    
    def add_entry(
        self,
        entry_id: str,
        question: str,
        answer: str,
        metadata: Dict[str, Any]
    ):
        """Add a knowledge entry to the vector store"""
        # Generate embedding
        embedding = self.model.encode(question).tolist()
        
        # Add to collection
        self.collection.add(
            ids=[entry_id],
            embeddings=[embedding],
            documents=[answer],
            metadatas=[{
                "question": question,
                **metadata
            }]
        )
    
    def search(
        self,
        query: str,
        top_k: int = 3
    ) -> List[Dict[str, Any]]:
        """Search for relevant knowledge entries"""
        # Generate query embedding
        query_embedding = self.model.encode(query).tolist()
        
        # Search
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k
        )
        
        # Format results
        formatted = []
        if results['ids'] and len(results['ids'][0]) > 0:
            for i in range(len(results['ids'][0])):
                formatted.append({
                    "id": results['ids'][0][i],
                    "content": results['documents'][0][i],
                    "similarity": 1 - results['distances'][0][i],  # Convert distance to similarity
                    "metadata": results['metadatas'][0][i]
                })
        
        return formatted
    
    def delete_entry(self, entry_id: str):
        """Delete an entry from the vector store"""
        self.collection.delete(ids=[entry_id])
    
    def get_all_entries(self) -> List[Dict[str, Any]]:
        """Get all entries"""
        results = self.collection.get()
        
        formatted = []
        if results['ids']:
            for i in range(len(results['ids'])):
                formatted.append({
                    "id": results['ids'][i],
                    "content": results['documents'][i],
                    "metadata": results['metadatas'][i]
                })
        
        return formatted

# Global instance
vector_service = VectorService()
```

### Step 9: Create Query Routes
```python
# knowledge_base/app/routes/query_routes.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
from app.services.vector_service import vector_service
from app.config import settings

router = APIRouter()

class QueryRequest(BaseModel):
    query: str
    intent: Optional[str] = None
    context: Optional[Dict[str, Any]] = None
    top_k: int = 3

class QueryResponse(BaseModel):
    success: bool
    data: Dict[str, Any]

@router.post("/query", response_model=QueryResponse)
async def query_knowledge_base(request: QueryRequest):
    """
    Query the knowledge base for relevant answers.
    This is the PRIMARY endpoint that Member 1 will call.
    """
    try:
        # Search vector database
        results = vector_service.search(
            query=request.query,
            top_k=request.top_k
        )
        
        if not results:
            return {
                "success": True,
                "data": {
                    "answer": "I don't have information about that. Let me connect you to a human agent.",
                    "confidence": 0.0,
                    "sources": [],
                    "suggestions": []
                }
            }
        
        # Get best match
        best_match = results[0]
        confidence = best_match['similarity']
        
        # Filter by threshold
        if confidence < settings.SIMILARITY_THRESHOLD:
            answer = "I'm not quite sure about that. Let me transfer you to someone who can help."
        else:
            answer = best_match['content']
        
        return {
            "success": True,
            "data": {
                "answer": answer,
                "confidence": confidence,
                "sources": results,
                "suggestions": [
                    r['metadata'].get('question', '')
                    for r in results[1:] if r['similarity'] > 0.6
                ][:2]
            }
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Step 10: Create Admin Routes
```python
# knowledge_base/app/routes/admin_routes.py
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Optional, List
from app.services.vector_service import vector_service
import uuid

router = APIRouter()

class KnowledgeEntry(BaseModel):
    question: str
    answer: str
    category: str
    keywords: Optional[List[str]] = []
    priority: str = "medium"

@router.post("/entries")
async def add_knowledge_entry(entry: KnowledgeEntry):
    """Add a new knowledge entry"""
    try:
        entry_id = f"kb_{uuid.uuid4().hex[:8]}"
        
        vector_service.add_entry(
            entry_id=entry_id,
            question=entry.question,
            answer=entry.answer,
            metadata={
                "category": entry.category,
                "keywords": ",".join(entry.keywords),
                "priority": entry.priority
            }
        )
        
        return {
            "success": True,
            "data": {
                "entry_id": entry_id,
                "message": "Knowledge entry added successfully"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/entries")
async def list_entries():
    """List all knowledge entries"""
    try:
        entries = vector_service.get_all_entries()
        return {
            "success": True,
            "data": {
                "count": len(entries),
                "entries": entries
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/entries/{entry_id}")
async def delete_entry(entry_id: str):
    """Delete a knowledge entry"""
    try:
        vector_service.delete_entry(entry_id)
        return {
            "success": True,
            "data": {
                "message": f"Entry {entry_id} deleted successfully"
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/stats")
async def get_statistics():
    """Get knowledge base statistics"""
    try:
        entries = vector_service.get_all_entries()
        
        # Count by category
        categories = {}
        for entry in entries:
            cat = entry['metadata'].get('category', 'uncategorized')
            categories[cat] = categories.get(cat, 0) + 1
        
        return {
            "success": True,
            "data": {
                "total_entries": len(entries),
                "categories": categories
            }
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
```

### Step 11: Create Sample FAQ Data
```json
# knowledge_base/data/faqs.json
[
  {
    "question": "What are your business hours?",
    "answer": "Our business hours are Monday to Friday, 9 AM to 6 PM IST. We are closed on weekends and public holidays.",
    "category": "general_info",
    "keywords": ["hours", "timing", "schedule", "open"],
    "priority": "high"
  },
  {
    "question": "How can I track my order?",
    "answer": "You can track your order by logging into your account and visiting the 'My Orders' section. You'll see real-time tracking information there.",
    "category": "orders",
    "keywords": ["track", "order", "shipping", "delivery"],
    "priority": "high"
  },
  {
    "question": "What is your refund policy?",
    "answer": "We offer a 30-day money-back guarantee. If you're not satisfied, contact our support team for a full refund within 30 days of purchase.",
    "category": "policies",
    "keywords": ["refund", "return", "money back", "policy"],
    "priority": "high"
  },
  {
    "question": "Do you offer international shipping?",
    "answer": "Yes, we ship to over 50 countries worldwide. Shipping costs and delivery times vary by location.",
    "category": "shipping",
    "keywords": ["international", "shipping", "worldwide", "delivery"],
    "priority": "medium"
  },
  {
    "question": "How do I reset my password?",
    "answer": "Click on 'Forgot Password' on the login page. Enter your email, and we'll send you a password reset link.",
    "category": "account",
    "keywords": ["password", "reset", "forgot", "login"],
    "priority": "medium"
  }
]
```

### Step 12: Create README for Your Module
```markdown
# Member 3: Knowledge Base Management

## Overview
Intelligent knowledge base system using vector search for FAQ retrieval.

## Technology
- FastAPI
- ChromaDB (vector database)
- Sentence Transformers (embeddings)

## Setup
\`\`\`bash
cd knowledge_base
pip install -r requirements.txt
\`\`\`

## Run
\`\`\`bash
python main.py
# Service starts on http://localhost:8002
\`\`\`

## API Docs
http://localhost:8002/docs
```

---

## 🚀 Getting Started Commands

```powershell
# 1. Navigate to project root
cd d:\Automated_call\Automated-voice-call

# 2. Create your branch
git checkout -b feature/member3-knowledge-base

# 3. Create directory structure
mkdir knowledge_base
cd knowledge_base

# 4. Create all the files (use the code snippets above)
# - Create requirements.txt
# - Create .env
# - Create main.py
# - Create app/config.py
# - Create app/main.py
# - Create app/routes/health_routes.py
# - Create app/routes/query_routes.py
# - Create app/routes/admin_routes.py
# - Create app/services/vector_service.py
# - Create data/faqs.json

# 5. Install dependencies
pip install -r requirements.txt

# 6. Run your service
python main.py

# 7. Test health endpoint
Invoke-RestMethod -Uri "http://localhost:8002/health"

# 8. When ready, commit and push
git add .
git commit -m "feat: Add Member 3 Knowledge Base module"
git push origin feature/member3-knowledge-base

# 9. Create Pull Request on GitHub
```

---

## ✅ Testing Your Implementation

### 1. Health Check
```powershell
Invoke-RestMethod -Uri "http://localhost:8002/health"
```

### 2. Add Sample FAQs
```powershell
# Load FAQs from JSON file (you'll need to create a script for this)
# Or add manually via API
```

### 3. Query Knowledge Base
```powershell
$body = @{
    query = "What are your business hours?"
    top_k = 3
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://localhost:8002/api/v1/knowledge/query" `
    -Method Post `
    -Body $body `
    -ContentType "application/json"
```

### 4. Test with Member 1
Once Member 1 integrates with your API, they will call:
```
POST http://localhost:8002/api/v1/knowledge/query
```

---

## 🔗 Integration with Member 1

Member 1 will update their `integration_service.py` to call your API:

```python
# In Member 1's code (backend/app/services/integration_service.py)
async def get_knowledge_response(self, query: str, intent: str):
    response = await self.session.post(
        f"{self.member3_url}/api/v1/knowledge/query",
        json={
            "query": query,
            "intent": intent,
            "top_k": 3
        }
    )
    return response.json()
```

---

## 📊 Deliverables Checklist

Before creating your Pull Request:

- [ ] All files created and organized properly
- [ ] Requirements.txt with all dependencies
- [ ] .env configuration file
- [ ] Health check endpoint working
- [ ] Query endpoint working
- [ ] Admin endpoints (add/delete/list) working
- [ ] Sample FAQ data loaded
- [ ] Vector search returning relevant results
- [ ] API documentation accessible at /docs
- [ ] README.md for your module
- [ ] Code tested locally
- [ ] Service runs on port 8002
- [ ] No errors in console
- [ ] Committed to feature branch
- [ ] Pull request created on GitHub

---

## 🎯 Success Criteria

Your module is ready when:
1. ✅ Service starts on port 8002
2. ✅ Health check returns success
3. ✅ Can add FAQ entries
4. ✅ Can query and get relevant answers
5. ✅ Vector search works with similarity scoring
6. ✅ API docs available at /docs
7. ✅ Member 1 can call your API successfully

---

## 💡 Tips

1. **Start Simple:** Get health check working first, then add features incrementally
2. **Test Often:** Test each endpoint as you build it
3. **Use Swagger:** FastAPI automatically generates /docs - use it for testing
4. **Copy Patterns:** Look at Member 1 and 2's code for consistency
5. **Ask for Help:** If stuck, share your error messages with the team
6. **Commit Frequently:** Make small commits as you build

---

## 📞 Need Help?

- Check Member 1's code: `backend/app/`
- Check Member 2's code: `speech_nlp/app/`
- Look at API contracts: `docs/api_contracts.md`
- FastAPI docs: https://fastapi.tiangolo.com/
- ChromaDB docs: https://docs.trychroma.com/

---

**Estimated Time:** 8-12 hours  
**Difficulty:** Medium  
**Priority:** High (required for 75% project completion)

Good luck! 🚀
