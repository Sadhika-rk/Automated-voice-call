-- =============================================================
-- FILE: 03_indexes.sql
-- PURPOSE: Create indexes for fast query performance
-- Run AFTER 02_tables.sql
-- =============================================================

-- ---- admin schema ----
CREATE INDEX IF NOT EXISTS idx_admin_users_email      ON admin.users(email);
CREATE INDEX IF NOT EXISTS idx_admin_users_role_id    ON admin.users(role_id);
CREATE INDEX IF NOT EXISTS idx_admin_sessions_user_id ON admin.sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_admin_sessions_token   ON admin.sessions(token);

-- ---- admission schema ----
CREATE INDEX IF NOT EXISTS idx_adm_enquiries_phone         ON admission.enquiries(phone_number);
CREATE INDEX IF NOT EXISTS idx_adm_enquiries_status        ON admission.enquiries(status);
CREATE INDEX IF NOT EXISTS idx_adm_enquiries_rank          ON admission.enquiries(entrance_rank);
CREATE INDEX IF NOT EXISTS idx_adm_enquiries_course        ON admission.enquiries(preferred_course);
CREATE INDEX IF NOT EXISTS idx_adm_enquiries_category      ON admission.enquiries(student_category);
CREATE INDEX IF NOT EXISTS idx_adm_enquiries_created_at    ON admission.enquiries(created_at DESC);

-- ---- admission_call schema ----
CREATE INDEX IF NOT EXISTS idx_adm_calls_call_id       ON admission_call.calls(call_id);
CREATE INDEX IF NOT EXISTS idx_adm_calls_phone         ON admission_call.calls(phone_number);
CREATE INDEX IF NOT EXISTS idx_adm_calls_status        ON admission_call.calls(status);
CREATE INDEX IF NOT EXISTS idx_adm_calls_enquiry_id    ON admission_call.calls(enquiry_id);
CREATE INDEX IF NOT EXISTS idx_adm_calls_started_at    ON admission_call.calls(started_at DESC);
CREATE INDEX IF NOT EXISTS idx_adm_transcripts_call    ON admission_call.transcripts(call_id_ref);
CREATE INDEX IF NOT EXISTS idx_adm_followups_call      ON admission_call.follow_ups(call_id_ref);
CREATE INDEX IF NOT EXISTS idx_adm_followups_scheduled ON admission_call.follow_ups(scheduled_at);

-- ---- alumni schema ----
CREATE INDEX IF NOT EXISTS idx_alm_profiles_phone         ON alumni.profiles(phone_number);
CREATE INDEX IF NOT EXISTS idx_alm_profiles_grad_year     ON alumni.profiles(graduation_year);
CREATE INDEX IF NOT EXISTS idx_alm_profiles_employment    ON alumni.profiles(employment_status);
CREATE INDEX IF NOT EXISTS idx_alm_profiles_degree        ON alumni.profiles(degree);
CREATE INDEX IF NOT EXISTS idx_alm_profiles_created_at    ON alumni.profiles(created_at DESC);

-- ---- alumni_call schema ----
CREATE INDEX IF NOT EXISTS idx_alm_calls_call_id       ON alumni_call.calls(call_id);
CREATE INDEX IF NOT EXISTS idx_alm_calls_phone         ON alumni_call.calls(phone_number);
CREATE INDEX IF NOT EXISTS idx_alm_calls_status        ON alumni_call.calls(status);
CREATE INDEX IF NOT EXISTS idx_alm_calls_alumni_id     ON alumni_call.calls(alumni_id);
CREATE INDEX IF NOT EXISTS idx_alm_calls_started_at    ON alumni_call.calls(started_at DESC);
CREATE INDEX IF NOT EXISTS idx_alm_transcripts_call    ON alumni_call.transcripts(call_id_ref);
CREATE INDEX IF NOT EXISTS idx_alm_followups_call      ON alumni_call.follow_ups(call_id_ref);
CREATE INDEX IF NOT EXISTS idx_alm_followups_scheduled ON alumni_call.follow_ups(scheduled_at);

-- ---- audit schema ----
CREATE INDEX IF NOT EXISTS idx_audit_schema_table ON audit.logs(schema_name, table_name);
CREATE INDEX IF NOT EXISTS idx_audit_changed_at   ON audit.logs(changed_at DESC);
CREATE INDEX IF NOT EXISTS idx_audit_operation    ON audit.logs(operation);

-- GIN index for JSONB columns (makes searching inside JSON fast)
CREATE INDEX IF NOT EXISTS idx_adm_transcript_json ON admission_call.transcripts USING gin(conversation_json);
CREATE INDEX IF NOT EXISTS idx_alm_transcript_json ON alumni_call.transcripts USING gin(conversation_json);
