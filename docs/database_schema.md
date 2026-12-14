# Database Schema

This document defines the database schema for the Voice Call Automation System.

**Note**: This schema is primarily the responsibility of **Member 4 (Database & Response Management)**, but all team members should be aware of the structure.

---

## Overview

The database consists of the following main tables:
- **calls**: Main call records
- **admission_responses**: Admission-specific data
- **alumni_responses**: Alumni-specific data
- **call_transcripts**: Conversation transcripts
- **users**: Admin users (optional)

---

## Tables

### 1. calls

Main table for storing all call records.

```sql
CREATE TABLE calls (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    call_id VARCHAR(50) UNIQUE NOT NULL,
    twilio_sid VARCHAR(50),
    phone_number VARCHAR(20) NOT NULL,
    category VARCHAR(20) NOT NULL, -- 'admission' or 'alumni'
    status VARCHAR(20) NOT NULL, -- 'initiated', 'in_progress', 'completed', 'failed', 'unanswered'
    started_at TIMESTAMP NOT NULL,
    ended_at TIMESTAMP,
    duration INTEGER, -- seconds
    recording_url VARCHAR(500),
    follow_up_required BOOLEAN DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_calls_call_id ON calls(call_id);
CREATE INDEX idx_calls_phone_number ON calls(phone_number);
CREATE INDEX idx_calls_category ON calls(category);
CREATE INDEX idx_calls_status ON calls(status);
CREATE INDEX idx_calls_started_at ON calls(started_at);
```

### 2. admission_responses

Stores data collected from admission enquiry calls.

```sql
CREATE TABLE admission_responses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    call_id UUID REFERENCES calls(id) ON DELETE CASCADE,
    response_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100),
    email VARCHAR(100),
    entrance_rank INTEGER,
    marks_12th DECIMAL(5,2),
    board VARCHAR(50),
    preferred_course VARCHAR(100),
    alternate_course VARCHAR(100),
    student_category VARCHAR(20), -- 'General', 'OBC', 'SC', 'ST'
    eligible BOOLEAN,
    questions_asked TEXT[], -- Array of questions student asked
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_admission_responses_call_id ON admission_responses(call_id);
CREATE INDEX idx_admission_responses_entrance_rank ON admission_responses(entrance_rank);
CREATE INDEX idx_admission_responses_preferred_course ON admission_responses(preferred_course);
```

### 3. alumni_responses

Stores data collected from alumni information calls.

```sql
CREATE TABLE alumni_responses (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    call_id UUID REFERENCES calls(id) ON DELETE CASCADE,
    response_id VARCHAR(50) UNIQUE NOT NULL,
    name VARCHAR(100),
    email VARCHAR(100),
    graduation_year INTEGER,
    degree VARCHAR(100),
    specialization VARCHAR(100),
    employment_status VARCHAR(50), -- 'employed', 'unemployed', 'self-employed', 'student'
    organization VARCHAR(200),
    designation VARCHAR(100),
    location VARCHAR(100),
    higher_studies BOOLEAN,
    higher_studies_institution VARCHAR(200),
    higher_studies_degree VARCHAR(100),
    salary_range VARCHAR(50), -- '0-5 LPA', '5-10 LPA', '10-15 LPA', '15+ LPA'
    willing_to_mentor BOOLEAN,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_alumni_responses_call_id ON alumni_responses(call_id);
CREATE INDEX idx_alumni_responses_graduation_year ON alumni_responses(graduation_year);
CREATE INDEX idx_alumni_responses_employment_status ON alumni_responses(employment_status);
```

### 4. call_transcripts

Stores full conversation transcripts.

```sql
CREATE TABLE call_transcripts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    call_id UUID REFERENCES calls(id) ON DELETE CASCADE,
    transcript TEXT NOT NULL,
    conversation_data JSONB, -- Full conversation history as JSON
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_transcripts_call_id ON call_transcripts(call_id);
```

### 5. users (Optional - for Admin Dashboard)

Stores admin user accounts.

```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(100) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    full_name VARCHAR(100),
    role VARCHAR(20) DEFAULT 'admin', -- 'admin', 'viewer'
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP
);

CREATE INDEX idx_users_email ON users(email);
```

---

## Relationships

```
calls (1) ──< (1) admission_responses
calls (1) ──< (1) alumni_responses
calls (1) ──< (1) call_transcripts
```

---

## Sample Data

### Sample Call Record

```sql
INSERT INTO calls (
    call_id, 
    twilio_sid, 
    phone_number, 
    category, 
    status, 
    started_at, 
    ended_at, 
    duration
) VALUES (
    'call_abc123xyz',
    'CA1234567890abcdef',
    '+919876543210',
    'admission',
    'completed',
    '2026-12-14 10:30:00',
    '2026-12-14 10:35:00',
    300
);
```

### Sample Admission Response

```sql
INSERT INTO admission_responses (
    call_id,
    response_id,
    name,
    entrance_rank,
    marks_12th,
    preferred_course,
    student_category,
    eligible
) VALUES (
    (SELECT id FROM calls WHERE call_id = 'call_abc123xyz'),
    'resp_adm_001',
    'John Doe',
    2500,
    85.5,
    'Computer Science',
    'General',
    TRUE
);
```

### Sample Alumni Response

```sql
INSERT INTO alumni_responses (
    call_id,
    response_id,
    name,
    graduation_year,
    degree,
    employment_status,
    organization,
    designation,
    higher_studies
) VALUES (
    (SELECT id FROM calls WHERE call_id = 'call_xyz789abc'),
    'resp_alumni_001',
    'Jane Smith',
    2020,
    'B.Tech Computer Science',
    'employed',
    'ABC Technologies',
    'Software Engineer',
    FALSE
);
```

---

## Database Views (Useful Queries)

### View: Call Statistics

```sql
CREATE VIEW call_statistics AS
SELECT 
    DATE(started_at) as call_date,
    category,
    status,
    COUNT(*) as total_calls,
    AVG(duration) as avg_duration
FROM calls
GROUP BY DATE(started_at), category, status;
```

### View: Recent Calls

```sql
CREATE VIEW recent_calls AS
SELECT 
    c.call_id,
    c.phone_number,
    c.category,
    c.status,
    c.started_at,
    c.duration,
    CASE 
        WHEN c.category = 'admission' THEN a.name
        WHEN c.category = 'alumni' THEN al.name
    END as caller_name
FROM calls c
LEFT JOIN admission_responses a ON c.id = a.call_id
LEFT JOIN alumni_responses al ON c.id = al.call_id
ORDER BY c.started_at DESC
LIMIT 50;
```

---

## Migration Scripts (Alembic)

### Create Initial Migration

```bash
# Generate migration
alembic revision --autogenerate -m "Create initial tables"

# Apply migration
alembic upgrade head
```

### Sample Migration File

```python
"""Create initial tables

Revision ID: 001
"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

def upgrade():
    # Create calls table
    op.create_table(
        'calls',
        sa.Column('id', postgresql.UUID(), nullable=False),
        sa.Column('call_id', sa.String(50), nullable=False),
        sa.Column('twilio_sid', sa.String(50), nullable=True),
        sa.Column('phone_number', sa.String(20), nullable=False),
        sa.Column('category', sa.String(20), nullable=False),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('started_at', sa.TIMESTAMP(), nullable=False),
        sa.Column('ended_at', sa.TIMESTAMP(), nullable=True),
        sa.Column('duration', sa.Integer(), nullable=True),
        sa.Column('recording_url', sa.String(500), nullable=True),
        sa.Column('created_at', sa.TIMESTAMP(), server_default=sa.text('now()'), nullable=True),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('call_id')
    )
    
    # Add indexes
    op.create_index('idx_calls_call_id', 'calls', ['call_id'])
    op.create_index('idx_calls_phone_number', 'calls', ['phone_number'])
    op.create_index('idx_calls_category', 'calls', ['category'])

def downgrade():
    op.drop_table('calls')
```

---

## Data Types

### PostgreSQL

- `UUID`: Unique identifiers
- `VARCHAR(n)`: Variable-length strings
- `TEXT`: Unlimited text
- `INTEGER`: Whole numbers
- `DECIMAL(p,s)`: Precise decimals
- `BOOLEAN`: True/false
- `TIMESTAMP`: Date and time
- `JSONB`: JSON data (indexed)
- `TEXT[]`: Array of text

### SQLite (Development)

- `TEXT`: All string types
- `INTEGER`: Whole numbers
- `REAL`: Decimals
- `BOOLEAN`: 0/1
- `TIMESTAMP`: TEXT in ISO format

---

## Backup & Maintenance

### Backup Commands

```bash
# PostgreSQL backup
pg_dump voice_automation_db > backup_$(date +%Y%m%d).sql

# Restore
psql voice_automation_db < backup_20261214.sql
```

### Maintenance Queries

```sql
-- Clean up old test data
DELETE FROM calls WHERE status = 'failed' AND started_at < NOW() - INTERVAL '30 days';

-- Get database size
SELECT pg_size_pretty(pg_database_size('voice_automation_db'));

-- Table sizes
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) AS size
FROM pg_tables 
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

---

**Document Version**: 1.0  
**Last Updated**: December 2026  
**Owner**: Member 4 (Database & Response Management)
