# Member 4: Implementation Guide
## Database, Dashboard & Response Management

**Owner**: Member 4 — saban199  
**Tech Stack**: PostgreSQL, FastAPI (Python), React, Chart.js  
**Port**: `http://localhost:8003/api/v1`  
**Last Updated**: December 2026

---

## What You Are Building

Your module is the **data backbone** of the entire system. Every call, every response, every conversation transcript flows through your database and your APIs. The admin dashboard you build is the only way administrators can see what the system collected.

### Your Three Deliverables
1. **PostgreSQL Database** — 6 schemas, 15+ tables, audit triggers, role-based access
2. **FastAPI Backend** — REST APIs that other members call to store data, and that the dashboard uses to read data
3. **React Admin Dashboard** — Visual interface for administrators to monitor calls and view collected data

---

## Folder Structure

```
member4/
├── database/
│   ├── 01_schemas.sql          ← Create the 6 schemas
│   ├── 02_tables.sql           ← All tables with constraints
│   ├── 03_indexes.sql          ← Performance indexes
│   ├── 04_views.sql            ← Useful pre-built queries
│   ├── 05_audit_triggers.sql   ← Auto-logging of changes
│   ├── 06_roles.sql            ← User roles and permissions
│   └── 07_seed_data.sql        ← Sample data for testing
│
├── backend/
│   ├── main.py                 ← FastAPI application entry
│   ├── requirements.txt
│   ├── .env
│   ├── app/
│   │   ├── config/
│   │   │   └── database.py     ← PostgreSQL connection
│   │   ├── models/
│   │   │   ├── admission.py    ← SQLAlchemy ORM models
│   │   │   ├── alumni.py
│   │   │   └── admin.py
│   │   ├── schemas/
│   │   │   ├── admission.py    ← Pydantic request/response schemas
│   │   │   ├── alumni.py
│   │   │   └── dashboard.py
│   │   ├── routes/
│   │   │   ├── calls.py        ← Call storage APIs
│   │   │   ├── responses.py    ← Admission/alumni response APIs
│   │   │   ├── dashboard.py    ← Dashboard stats APIs
│   │   │   └── auth.py         ← Admin login
│   │   └── services/
│   │       ├── call_service.py
│   │       └── dashboard_service.py
│   └── alembic/                ← Database migrations
│
└── frontend/
    ├── package.json
    ├── src/
    │   ├── App.jsx
    │   ├── pages/
    │   │   ├── Dashboard.jsx   ← Stats overview
    │   │   ├── Calls.jsx       ← Call history table
    │   │   ├── Admissions.jsx  ← Admission responses
    │   │   └── Alumni.jsx      ← Alumni responses
    │   ├── components/
    │   │   ├── StatCard.jsx
    │   │   ├── CallsTable.jsx
    │   │   └── Charts.jsx
    │   └── api/
    │       └── client.js       ← Axios API calls
    └── public/
```

---

## Step-by-Step Setup

### Step 1: PostgreSQL Setup

You already have PostgreSQL and pgAdmin installed. Follow these steps:

1. Open **pgAdmin**
2. Create a new database:
   - Right-click "Databases" → Create → Database
   - Name: `voice_automation_db`
   - Owner: `postgres`

3. Open the **Query Tool** on `voice_automation_db`
4. Run the SQL files in order:
   - `01_schemas.sql` first
   - Then `02_tables.sql`, `03_indexes.sql`, etc.

### Step 2: Backend Setup

```bash
# Go to member4/backend directory
cd member4/backend

# Create virtual environment
python -m venv venv

# Activate it (Windows PowerShell)
venv\Scripts\Activate.ps1

# Install packages
pip install -r requirements.txt

# Create .env file and fill in your values
# (copy .env.example)

# Start the server
uvicorn main:app --reload --port 8003
```

### Step 3: Frontend Setup

```bash
cd member4/frontend

# Install packages
npm install

# Start development server
npm start
```

---

## Database Design Explanation

### Why 6 Schemas?

PostgreSQL schemas are like folders inside a database. Using separate schemas keeps things organized and lets you control who can access what.

| Schema | Contains | Who uses it |
|--------|----------|-------------|
| `admission` | Student enquiry data | Admission Staff |
| `admission_call` | Admission call records & transcripts | Admission Staff |
| `alumni` | Alumni profile data | Alumni Staff |
| `alumni_call` | Alumni call records & transcripts | Alumni Staff |
| `admin` | Admin users, roles, sessions | Super Admin |
| `audit` | Automatic change logs | Super Admin |

### Role-Based Access

Three admin roles with different permissions:

| Role | Can See | Can Do |
|------|---------|--------|
| `super_admin` | Everything | Full access, user management |
| `admission_staff` | Admission data only | View, export admission calls |
| `alumni_staff` | Alumni data only | View, export alumni calls |

---

## API Quick Reference

Your backend runs on port **8003**. These are the endpoints other members will call:

| Method | URL | Used By | Purpose |
|--------|-----|---------|---------|
| `POST` | `/api/v1/calls/store` | Member 1 | Save a completed call |
| `POST` | `/api/v1/responses/admission` | Member 1 | Save admission data |
| `POST` | `/api/v1/responses/alumni` | Member 1 | Save alumni data |
| `PATCH` | `/api/v1/calls/{call_id}/status` | Member 1 | Update call status |
| `GET` | `/api/v1/calls/history` | Dashboard | List call history |
| `GET` | `/api/v1/dashboard/stats` | Dashboard | Overview numbers |
| `GET` | `/api/v1/calls/{call_id}/transcript` | Dashboard | View transcript |
| `POST` | `/api/v1/auth/login` | Dashboard | Admin login |

---

## Integration: How Member 1 Calls Your APIs

After every call ends, Member 1's system sends this data to your backend:

```
Call completes
     │
     ▼
POST /api/v1/calls/store       ← saves call_id, phone, duration, transcript
     │
     ▼
POST /api/v1/responses/admission  OR  /api/v1/responses/alumni
                                   ← saves collected data (rank, course, etc.)
```

Your job is to receive this, validate it, and store it in PostgreSQL.

---

## Testing Your APIs

Once your backend is running at `http://localhost:8003`, you can test it at:

```
http://localhost:8003/docs
```

This opens Swagger UI — a visual interface where you can test every endpoint directly in your browser without writing any code.

---

## Common Beginner Mistakes to Avoid

1. **Don't forget to run SQL files in order** — tables depend on schemas existing first
2. **Always activate your virtual environment** before running Python
3. **Keep `.env` out of git** — your `.gitignore` already handles this
4. **Test with Swagger UI** before connecting Member 1
5. **Use `UUID` not integer IDs** — the whole team is using UUIDs

---

**Next Steps Checklist**

- [ ] Run all SQL files in pgAdmin
- [ ] Confirm all 6 schemas exist in pgAdmin
- [ ] Start backend and confirm `/docs` opens
- [ ] Test `POST /api/v1/calls/store` with sample data
- [ ] Share your `.env.example` values with the team
- [ ] Connect frontend to backend
- [ ] Show dashboard to team for feedback
