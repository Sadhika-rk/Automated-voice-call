-- =============================================================
-- FILE: 05_audit_triggers.sql
-- PURPOSE: Automatically log all INSERT, UPDATE, DELETE
--          operations across all operational tables into audit.logs
-- Run AFTER 04_views.sql
-- =============================================================


-- ----------------------------------------------------------------
-- STEP 1: Create the shared audit function
-- This single function is called by every trigger below.
-- It captures old and new row data as JSONB automatically.
-- ----------------------------------------------------------------
CREATE OR REPLACE FUNCTION audit.log_change()
RETURNS TRIGGER AS $$
BEGIN
    INSERT INTO audit.logs (
        schema_name,
        table_name,
        operation,
        record_id,
        old_data,
        new_data,
        changed_by,
        changed_at
    ) VALUES (
        TG_TABLE_SCHEMA,                                -- e.g. 'admission'
        TG_TABLE_NAME,                                  -- e.g. 'enquiries'
        TG_OP,                                          -- 'INSERT', 'UPDATE', or 'DELETE'
        CASE
            WHEN TG_OP = 'DELETE' THEN OLD.id::TEXT
            ELSE NEW.id::TEXT
        END,
        CASE WHEN TG_OP = 'INSERT' THEN NULL ELSE to_jsonb(OLD) END,
        CASE WHEN TG_OP = 'DELETE' THEN NULL ELSE to_jsonb(NEW) END,
        current_user,                                   -- PostgreSQL session user
        NOW()
    );
    RETURN NULL;  -- AFTER trigger, return value is ignored
END;
$$ LANGUAGE plpgsql SECURITY DEFINER;

COMMENT ON FUNCTION audit.log_change() IS
    'Generic AFTER trigger function that records all row-level changes to audit.logs';


-- ----------------------------------------------------------------
-- STEP 2: Attach the audit trigger to every operational table
-- ----------------------------------------------------------------

-- admission.enquiries
DROP TRIGGER IF EXISTS trg_audit_admission_enquiries ON admission.enquiries;
CREATE TRIGGER trg_audit_admission_enquiries
AFTER INSERT OR UPDATE OR DELETE ON admission.enquiries
FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- admission_call.calls
DROP TRIGGER IF EXISTS trg_audit_adm_calls ON admission_call.calls;
CREATE TRIGGER trg_audit_adm_calls
AFTER INSERT OR UPDATE OR DELETE ON admission_call.calls
FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- admission_call.transcripts
DROP TRIGGER IF EXISTS trg_audit_adm_transcripts ON admission_call.transcripts;
CREATE TRIGGER trg_audit_adm_transcripts
AFTER INSERT OR UPDATE OR DELETE ON admission_call.transcripts
FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- admission_call.follow_ups
DROP TRIGGER IF EXISTS trg_audit_adm_followups ON admission_call.follow_ups;
CREATE TRIGGER trg_audit_adm_followups
AFTER INSERT OR UPDATE OR DELETE ON admission_call.follow_ups
FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- alumni.profiles
DROP TRIGGER IF EXISTS trg_audit_alumni_profiles ON alumni.profiles;
CREATE TRIGGER trg_audit_alumni_profiles
AFTER INSERT OR UPDATE OR DELETE ON alumni.profiles
FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- alumni_call.calls
DROP TRIGGER IF EXISTS trg_audit_alm_calls ON alumni_call.calls;
CREATE TRIGGER trg_audit_alm_calls
AFTER INSERT OR UPDATE OR DELETE ON alumni_call.calls
FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- alumni_call.transcripts
DROP TRIGGER IF EXISTS trg_audit_alm_transcripts ON alumni_call.transcripts;
CREATE TRIGGER trg_audit_alm_transcripts
AFTER INSERT OR UPDATE OR DELETE ON alumni_call.transcripts
FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- alumni_call.follow_ups
DROP TRIGGER IF EXISTS trg_audit_alm_followups ON alumni_call.follow_ups;
CREATE TRIGGER trg_audit_alm_followups
AFTER INSERT OR UPDATE OR DELETE ON alumni_call.follow_ups
FOR EACH ROW EXECUTE FUNCTION audit.log_change();

-- admin.users
DROP TRIGGER IF EXISTS trg_audit_admin_users ON admin.users;
CREATE TRIGGER trg_audit_admin_users
AFTER INSERT OR UPDATE OR DELETE ON admin.users
FOR EACH ROW EXECUTE FUNCTION audit.log_change();


-- ----------------------------------------------------------------
-- STEP 3: Auto-update the updated_at column on every UPDATE
-- ----------------------------------------------------------------
CREATE OR REPLACE FUNCTION admin.set_updated_at()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Attach updated_at trigger to all tables that have this column
DROP TRIGGER IF EXISTS trg_updated_at_enquiries ON admission.enquiries;
CREATE TRIGGER trg_updated_at_enquiries
BEFORE UPDATE ON admission.enquiries
FOR EACH ROW EXECUTE FUNCTION admin.set_updated_at();

DROP TRIGGER IF EXISTS trg_updated_at_adm_calls ON admission_call.calls;
CREATE TRIGGER trg_updated_at_adm_calls
BEFORE UPDATE ON admission_call.calls
FOR EACH ROW EXECUTE FUNCTION admin.set_updated_at();

DROP TRIGGER IF EXISTS trg_updated_at_adm_followups ON admission_call.follow_ups;
CREATE TRIGGER trg_updated_at_adm_followups
BEFORE UPDATE ON admission_call.follow_ups
FOR EACH ROW EXECUTE FUNCTION admin.set_updated_at();

DROP TRIGGER IF EXISTS trg_updated_at_alm_profiles ON alumni.profiles;
CREATE TRIGGER trg_updated_at_alm_profiles
BEFORE UPDATE ON alumni.profiles
FOR EACH ROW EXECUTE FUNCTION admin.set_updated_at();

DROP TRIGGER IF EXISTS trg_updated_at_alm_calls ON alumni_call.calls;
CREATE TRIGGER trg_updated_at_alm_calls
BEFORE UPDATE ON alumni_call.calls
FOR EACH ROW EXECUTE FUNCTION admin.set_updated_at();

DROP TRIGGER IF EXISTS trg_updated_at_alm_followups ON alumni_call.follow_ups;
CREATE TRIGGER trg_updated_at_alm_followups
BEFORE UPDATE ON alumni_call.follow_ups
FOR EACH ROW EXECUTE FUNCTION admin.set_updated_at();

DROP TRIGGER IF EXISTS trg_updated_at_admin_users ON admin.users;
CREATE TRIGGER trg_updated_at_admin_users
BEFORE UPDATE ON admin.users
FOR EACH ROW EXECUTE FUNCTION admin.set_updated_at();


-- Verify triggers were created
SELECT trigger_schema, trigger_name, event_object_table, event_manipulation
FROM information_schema.triggers
WHERE trigger_schema IN ('admission','admission_call','alumni','alumni_call','admin')
ORDER BY trigger_schema, event_object_table;
