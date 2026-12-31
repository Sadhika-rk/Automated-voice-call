-- =============================================================
-- FILE: 06_roles.sql
-- PURPOSE: Create PostgreSQL database roles and grant permissions
--          based on the three admin role types
-- Run AFTER 05_audit_triggers.sql
-- =============================================================

-- ----------------------------------------------------------------
-- Create PostgreSQL database roles (not to be confused with
-- the admin.roles table — these are actual DB-level roles)
-- ----------------------------------------------------------------

-- Drop if they exist (useful during development resets)
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'voice_super_admin') THEN
        CREATE ROLE voice_super_admin LOGIN PASSWORD 'SuperAdmin@2024!';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'voice_admission_staff') THEN
        CREATE ROLE voice_admission_staff LOGIN PASSWORD 'AdmStaff@2024!';
    END IF;
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'voice_alumni_staff') THEN
        CREATE ROLE voice_alumni_staff LOGIN PASSWORD 'AlumStaff@2024!';
    END IF;
END
$$;


-- ----------------------------------------------------------------
-- SUPER ADMIN — full access to everything
-- ----------------------------------------------------------------
GRANT USAGE ON SCHEMA admission, admission_call, alumni, alumni_call, admin, audit
    TO voice_super_admin;

GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA admission      TO voice_super_admin;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA admission_call TO voice_super_admin;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA alumni         TO voice_super_admin;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA alumni_call    TO voice_super_admin;
GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA admin          TO voice_super_admin;
GRANT SELECT                          ON ALL TABLES IN SCHEMA audit          TO voice_super_admin;

-- Allow super admin to manage sequences (needed for BIGSERIAL in audit.logs)
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA audit TO voice_super_admin;


-- ----------------------------------------------------------------
-- ADMISSION STAFF — admission data only, no alumni, no audit
-- ----------------------------------------------------------------
GRANT USAGE ON SCHEMA admission, admission_call TO voice_admission_staff;

GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA admission      TO voice_admission_staff;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA admission_call TO voice_admission_staff;

-- Cannot delete, cannot access alumni or audit schemas


-- ----------------------------------------------------------------
-- ALUMNI STAFF — alumni data only, no admission, no audit
-- ----------------------------------------------------------------
GRANT USAGE ON SCHEMA alumni, alumni_call TO voice_alumni_staff;

GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA alumni      TO voice_alumni_staff;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA alumni_call TO voice_alumni_staff;

-- Cannot delete, cannot access admission or audit schemas


-- ----------------------------------------------------------------
-- Application user (used by the FastAPI backend)
-- This user has just enough access to do its job
-- ----------------------------------------------------------------
DO $$
BEGIN
    IF NOT EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'voice_app') THEN
        CREATE ROLE voice_app LOGIN PASSWORD 'AppUser@2024!';
    END IF;
END
$$;

GRANT USAGE ON SCHEMA admission, admission_call, alumni, alumni_call, admin, audit
    TO voice_app;

GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA admission      TO voice_app;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA admission_call TO voice_app;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA alumni         TO voice_app;
GRANT SELECT, INSERT, UPDATE ON ALL TABLES IN SCHEMA alumni_call    TO voice_app;
GRANT SELECT                  ON ALL TABLES IN SCHEMA admin          TO voice_app;
GRANT SELECT                  ON ALL TABLES IN SCHEMA audit          TO voice_app;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA audit TO voice_app;

-- ----------------------------------------------------------------
-- Ensure future tables in these schemas also get the same grants
-- ----------------------------------------------------------------
ALTER DEFAULT PRIVILEGES IN SCHEMA admission
    GRANT SELECT, INSERT, UPDATE ON TABLES TO voice_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA admission_call
    GRANT SELECT, INSERT, UPDATE ON TABLES TO voice_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA alumni
    GRANT SELECT, INSERT, UPDATE ON TABLES TO voice_app;
ALTER DEFAULT PRIVILEGES IN SCHEMA alumni_call
    GRANT SELECT, INSERT, UPDATE ON TABLES TO voice_app;

-- Verify roles
SELECT rolname, rolcanlogin FROM pg_roles
WHERE rolname LIKE 'voice_%'
ORDER BY rolname;
