-- =============================================================
-- FILE: 02_tables.sql
-- PURPOSE: Create all tables in the 6 schemas
-- Run AFTER 01_schemas.sql
-- =============================================================

-- Enable the UUID generation extension
CREATE EXTENSION IF NOT EXISTS "pgcrypto";


-- =============================================================
-- SCHEMA: admin  (create first — other tables reference it)
-- =============================================================

CREATE TABLE IF NOT EXISTS admin.roles (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    role_name       VARCHAR(50) UNIQUE NOT NULL,
    description     TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

COMMENT ON TABLE admin.roles IS 'Available roles: super_admin, admission_staff, alumni_staff';

-- Insert default roles immediately
INSERT INTO admin.roles (role_name, description) VALUES
    ('super_admin',      'Full access to everything — user management, all data'),
    ('admission_staff',  'View and export admission call data only'),
    ('alumni_staff',     'View and export alumni call data only')
ON CONFLICT (role_name) DO NOTHING;


CREATE TABLE IF NOT EXISTS admin.users (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    full_name       VARCHAR(100) NOT NULL,
    email           VARCHAR(150) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    role_id         UUID        REFERENCES admin.roles(id) ON DELETE RESTRICT,
    is_active       BOOLEAN     DEFAULT TRUE,
    last_login      TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    created_by      UUID        REFERENCES admin.users(id) ON DELETE SET NULL,
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_by      UUID        REFERENCES admin.users(id) ON DELETE SET NULL
);

COMMENT ON TABLE admin.users IS 'Admin portal users with role-based permissions';


CREATE TABLE IF NOT EXISTS admin.sessions (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id         UUID        NOT NULL REFERENCES admin.users(id) ON DELETE CASCADE,
    token           TEXT        UNIQUE NOT NULL,
    ip_address      VARCHAR(45),
    user_agent      TEXT,
    expires_at      TIMESTAMPTZ NOT NULL,
    created_at      TIMESTAMPTZ DEFAULT NOW()
);

COMMENT ON TABLE admin.sessions IS 'Active JWT sessions for logged-in admin users';


-- =============================================================
-- SCHEMA: admission
-- Stores enquiry profile data for prospective students
-- =============================================================

CREATE TABLE IF NOT EXISTS admission.enquiries (
    id                  UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    phone_number        VARCHAR(20) NOT NULL,
    name                VARCHAR(100),
    email               VARCHAR(150),
    entrance_rank       INTEGER,
    marks_12th          NUMERIC(5,2),   -- e.g. 85.50
    board               VARCHAR(80),    -- CBSE, ICSE, State Board name
    preferred_course    VARCHAR(100),
    alternate_course    VARCHAR(100),
    student_category    VARCHAR(20)     CHECK (student_category IN ('General','OBC','SC','ST','EWS')),
    eligible            BOOLEAN,
    questions_asked     TEXT[],         -- Array: questions the student asked during the call
    follow_up_required  BOOLEAN         DEFAULT FALSE,
    follow_up_notes     TEXT,
    status              VARCHAR(30)     DEFAULT 'pending'
                                        CHECK (status IN ('pending','contacted','enrolled','not_interested','follow_up')),
    created_at          TIMESTAMPTZ     DEFAULT NOW(),
    created_by          UUID            REFERENCES admin.users(id) ON DELETE SET NULL,
    updated_at          TIMESTAMPTZ     DEFAULT NOW(),
    updated_by          UUID            REFERENCES admin.users(id) ON DELETE SET NULL
);

COMMENT ON TABLE admission.enquiries IS 'Prospective student data collected from admission calls';


-- =============================================================
-- SCHEMA: admission_call
-- Stores call records and transcripts for admission calls
-- =============================================================

CREATE TABLE IF NOT EXISTS admission_call.calls (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    call_id         VARCHAR(80) UNIQUE NOT NULL,  -- ID from Member 1
    twilio_sid      VARCHAR(80),                   -- Twilio's own call SID
    phone_number    VARCHAR(20) NOT NULL,
    enquiry_id      UUID        REFERENCES admission.enquiries(id) ON DELETE SET NULL,
    status          VARCHAR(30) NOT NULL DEFAULT 'initiated'
                                CHECK (status IN (
                                    'initiated','ringing','answered',
                                    'in_progress','completed','failed',
                                    'unanswered','busy','cancelled'
                                )),
    attempt_number  INTEGER     DEFAULT 1,         -- 1st call, 2nd retry, etc.
    started_at      TIMESTAMPTZ,
    ended_at        TIMESTAMPTZ,
    duration_seconds INTEGER,
    recording_url   TEXT,
    follow_up_required BOOLEAN  DEFAULT FALSE,
    notes           TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    created_by      UUID        REFERENCES admin.users(id) ON DELETE SET NULL,
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_by      UUID        REFERENCES admin.users(id) ON DELETE SET NULL
);

COMMENT ON TABLE admission_call.calls IS 'All admission call records — one row per call attempt';


CREATE TABLE IF NOT EXISTS admission_call.transcripts (
    id                  UUID    PRIMARY KEY DEFAULT gen_random_uuid(),
    call_id_ref         UUID    NOT NULL REFERENCES admission_call.calls(id) ON DELETE CASCADE,
    full_transcript     TEXT,                -- Plain text version of entire conversation
    conversation_json   JSONB,               -- Structured: [{speaker, text, timestamp}, ...]
    total_turns         INTEGER DEFAULT 0,   -- How many back-and-forth exchanges happened
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

COMMENT ON TABLE admission_call.transcripts IS 'Full conversation transcripts for admission calls';


CREATE TABLE IF NOT EXISTS admission_call.follow_ups (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    call_id_ref     UUID        NOT NULL REFERENCES admission_call.calls(id) ON DELETE CASCADE,
    scheduled_at    TIMESTAMPTZ NOT NULL,
    reason          TEXT,
    completed       BOOLEAN     DEFAULT FALSE,
    completed_at    TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    created_by      UUID        REFERENCES admin.users(id) ON DELETE SET NULL,
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_by      UUID        REFERENCES admin.users(id) ON DELETE SET NULL
);

COMMENT ON TABLE admission_call.follow_ups IS 'Scheduled follow-up calls for admission enquiries';


-- =============================================================
-- SCHEMA: alumni
-- Stores alumni profile data
-- =============================================================

CREATE TABLE IF NOT EXISTS alumni.profiles (
    id                          UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    phone_number                VARCHAR(20) NOT NULL,
    name                        VARCHAR(100),
    email                       VARCHAR(150),
    graduation_year             INTEGER,
    degree                      VARCHAR(100),   -- e.g. B.Tech Computer Science
    specialization              VARCHAR(100),
    employment_status           VARCHAR(30)     CHECK (employment_status IN (
                                                    'employed','unemployed','self_employed',
                                                    'student','freelancer','other'
                                                )),
    organization                VARCHAR(200),
    designation                 VARCHAR(100),
    work_location               VARCHAR(100),
    higher_studies              BOOLEAN,
    higher_studies_institution  VARCHAR(200),
    higher_studies_degree       VARCHAR(100),
    higher_studies_country      VARCHAR(80),
    salary_range                VARCHAR(30)     CHECK (salary_range IN (
                                                    'below_3lpa','3_5lpa','5_10lpa',
                                                    '10_15lpa','15_plus_lpa','not_disclosed'
                                                )),
    willing_to_mentor           BOOLEAN         DEFAULT FALSE,
    linkedin_profile            TEXT,
    created_at                  TIMESTAMPTZ     DEFAULT NOW(),
    created_by                  UUID            REFERENCES admin.users(id) ON DELETE SET NULL,
    updated_at                  TIMESTAMPTZ     DEFAULT NOW(),
    updated_by                  UUID            REFERENCES admin.users(id) ON DELETE SET NULL
);

COMMENT ON TABLE alumni.profiles IS 'Alumni profile and employment data collected from alumni calls';


-- =============================================================
-- SCHEMA: alumni_call
-- Stores call records and transcripts for alumni calls
-- =============================================================

CREATE TABLE IF NOT EXISTS alumni_call.calls (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    call_id         VARCHAR(80) UNIQUE NOT NULL,
    twilio_sid      VARCHAR(80),
    phone_number    VARCHAR(20) NOT NULL,
    alumni_id       UUID        REFERENCES alumni.profiles(id) ON DELETE SET NULL,
    status          VARCHAR(30) NOT NULL DEFAULT 'initiated'
                                CHECK (status IN (
                                    'initiated','ringing','answered',
                                    'in_progress','completed','failed',
                                    'unanswered','busy','cancelled'
                                )),
    attempt_number  INTEGER     DEFAULT 1,
    started_at      TIMESTAMPTZ,
    ended_at        TIMESTAMPTZ,
    duration_seconds INTEGER,
    recording_url   TEXT,
    follow_up_required BOOLEAN  DEFAULT FALSE,
    notes           TEXT,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    created_by      UUID        REFERENCES admin.users(id) ON DELETE SET NULL,
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_by      UUID        REFERENCES admin.users(id) ON DELETE SET NULL
);

COMMENT ON TABLE alumni_call.calls IS 'All alumni call records — one row per call attempt';


CREATE TABLE IF NOT EXISTS alumni_call.transcripts (
    id                  UUID    PRIMARY KEY DEFAULT gen_random_uuid(),
    call_id_ref         UUID    NOT NULL REFERENCES alumni_call.calls(id) ON DELETE CASCADE,
    full_transcript     TEXT,
    conversation_json   JSONB,
    total_turns         INTEGER DEFAULT 0,
    created_at          TIMESTAMPTZ DEFAULT NOW()
);

COMMENT ON TABLE alumni_call.transcripts IS 'Full conversation transcripts for alumni calls';


CREATE TABLE IF NOT EXISTS alumni_call.follow_ups (
    id              UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    call_id_ref     UUID        NOT NULL REFERENCES alumni_call.calls(id) ON DELETE CASCADE,
    scheduled_at    TIMESTAMPTZ NOT NULL,
    reason          TEXT,
    completed       BOOLEAN     DEFAULT FALSE,
    completed_at    TIMESTAMPTZ,
    created_at      TIMESTAMPTZ DEFAULT NOW(),
    created_by      UUID        REFERENCES admin.users(id) ON DELETE SET NULL,
    updated_at      TIMESTAMPTZ DEFAULT NOW(),
    updated_by      UUID        REFERENCES admin.users(id) ON DELETE SET NULL
);

COMMENT ON TABLE alumni_call.follow_ups IS 'Scheduled follow-up calls for alumni';


-- =============================================================
-- SCHEMA: audit  (populated automatically by triggers in 05_audit_triggers.sql)
-- =============================================================

CREATE TABLE IF NOT EXISTS audit.logs (
    id              BIGSERIAL   PRIMARY KEY,
    schema_name     VARCHAR(50) NOT NULL,
    table_name      VARCHAR(100) NOT NULL,
    operation       VARCHAR(10) NOT NULL CHECK (operation IN ('INSERT','UPDATE','DELETE')),
    record_id       TEXT,       -- the UUID of the row that changed, as text
    old_data        JSONB,      -- row data BEFORE the change (NULL for INSERT)
    new_data        JSONB,      -- row data AFTER the change (NULL for DELETE)
    changed_by      TEXT,       -- database user or admin user email if available
    changed_at      TIMESTAMPTZ DEFAULT NOW()
);

COMMENT ON TABLE audit.logs IS 'Immutable audit trail — never update or delete rows here';

-- Verify all tables
SELECT schemaname, tablename 
FROM pg_tables 
WHERE schemaname IN ('admission','admission_call','alumni','alumni_call','admin','audit')
ORDER BY schemaname, tablename;
