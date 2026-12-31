-- =============================================================
-- FILE: 04_views.sql
-- PURPOSE: Pre-built queries for common dashboard needs
-- Run AFTER 03_indexes.sql
-- =============================================================


-- ----------------------------------------------------------------
-- VIEW: Combined recent calls (admission + alumni in one list)
-- Used by: Dashboard "Recent Calls" section
-- ----------------------------------------------------------------
CREATE OR REPLACE VIEW admin.view_recent_calls AS
SELECT
    ac.id,
    ac.call_id,
    'admission'             AS category,
    ac.phone_number,
    e.name                  AS caller_name,
    ac.status,
    ac.attempt_number,
    ac.started_at,
    ac.ended_at,
    ac.duration_seconds,
    ac.follow_up_required
FROM admission_call.calls ac
LEFT JOIN admission.enquiries e ON ac.enquiry_id = e.id

UNION ALL

SELECT
    alc.id,
    alc.call_id,
    'alumni'                AS category,
    alc.phone_number,
    alp.name                AS caller_name,
    alc.status,
    alc.attempt_number,
    alc.started_at,
    alc.ended_at,
    alc.duration_seconds,
    alc.follow_up_required
FROM alumni_call.calls alc
LEFT JOIN alumni.profiles alp ON alc.alumni_id = alp.id

ORDER BY started_at DESC;

COMMENT ON VIEW admin.view_recent_calls IS 'Latest calls from both admission and alumni workflows';


-- ----------------------------------------------------------------
-- VIEW: Dashboard statistics summary
-- Used by: Dashboard stats cards
-- ----------------------------------------------------------------
CREATE OR REPLACE VIEW admin.view_dashboard_stats AS
WITH admission_stats AS (
    SELECT
        COUNT(*)                                                        AS total,
        COUNT(*) FILTER (WHERE status = 'completed')                   AS completed,
        COUNT(*) FILTER (WHERE status = 'failed')                      AS failed,
        COUNT(*) FILTER (WHERE status = 'unanswered')                  AS unanswered,
        COUNT(*) FILTER (WHERE status IN ('initiated','in_progress'))  AS in_progress,
        COUNT(*) FILTER (WHERE follow_up_required = TRUE)              AS needs_followup,
        ROUND(AVG(duration_seconds))                                   AS avg_duration_sec
    FROM admission_call.calls
),
alumni_stats AS (
    SELECT
        COUNT(*)                                                        AS total,
        COUNT(*) FILTER (WHERE status = 'completed')                   AS completed,
        COUNT(*) FILTER (WHERE status = 'failed')                      AS failed,
        COUNT(*) FILTER (WHERE status = 'unanswered')                  AS unanswered,
        COUNT(*) FILTER (WHERE status IN ('initiated','in_progress'))  AS in_progress,
        COUNT(*) FILTER (WHERE follow_up_required = TRUE)              AS needs_followup,
        ROUND(AVG(duration_seconds))                                   AS avg_duration_sec
    FROM alumni_call.calls
)
SELECT
    -- Admission numbers
    a.total             AS admission_total,
    a.completed         AS admission_completed,
    a.failed            AS admission_failed,
    a.unanswered        AS admission_unanswered,
    a.in_progress       AS admission_in_progress,
    a.needs_followup    AS admission_needs_followup,
    a.avg_duration_sec  AS admission_avg_duration,
    -- Alumni numbers
    b.total             AS alumni_total,
    b.completed         AS alumni_completed,
    b.failed            AS alumni_failed,
    b.unanswered        AS alumni_unanswered,
    b.in_progress       AS alumni_in_progress,
    b.needs_followup    AS alumni_needs_followup,
    b.avg_duration_sec  AS alumni_avg_duration,
    -- Combined
    (a.total + b.total)             AS grand_total_calls,
    (a.completed + b.completed)     AS grand_total_completed
FROM admission_stats a, alumni_stats b;

COMMENT ON VIEW admin.view_dashboard_stats IS 'Aggregated statistics for the admin dashboard';


-- ----------------------------------------------------------------
-- VIEW: Daily call counts for the last 30 days (for line charts)
-- ----------------------------------------------------------------
CREATE OR REPLACE VIEW admin.view_daily_call_counts AS
SELECT
    DATE(started_at)    AS call_date,
    'admission'         AS category,
    COUNT(*)            AS total_calls,
    COUNT(*) FILTER (WHERE status = 'completed')    AS completed,
    COUNT(*) FILTER (WHERE status = 'failed')       AS failed
FROM admission_call.calls
WHERE started_at >= NOW() - INTERVAL '30 days'
GROUP BY DATE(started_at)

UNION ALL

SELECT
    DATE(started_at),
    'alumni',
    COUNT(*),
    COUNT(*) FILTER (WHERE status = 'completed'),
    COUNT(*) FILTER (WHERE status = 'failed')
FROM alumni_call.calls
WHERE started_at >= NOW() - INTERVAL '30 days'
GROUP BY DATE(started_at)

ORDER BY call_date DESC, category;

COMMENT ON VIEW admin.view_daily_call_counts IS '30-day call counts for dashboard line chart';


-- ----------------------------------------------------------------
-- VIEW: Admission enquiries with their latest call status
-- Used by: Admissions page table
-- ----------------------------------------------------------------
CREATE OR REPLACE VIEW admin.view_admission_enquiries AS
SELECT
    e.id,
    e.phone_number,
    e.name,
    e.email,
    e.entrance_rank,
    e.marks_12th,
    e.preferred_course,
    e.student_category,
    e.eligible,
    e.status             AS enquiry_status,
    e.follow_up_required,
    latest_call.call_id,
    latest_call.status   AS last_call_status,
    latest_call.started_at AS last_called_at,
    latest_call.attempt_number,
    e.created_at
FROM admission.enquiries e
LEFT JOIN LATERAL (
    SELECT call_id, status, started_at, attempt_number
    FROM admission_call.calls
    WHERE enquiry_id = e.id
    ORDER BY started_at DESC
    LIMIT 1
) latest_call ON TRUE
ORDER BY e.created_at DESC;

COMMENT ON VIEW admin.view_admission_enquiries IS 'Admission enquiries joined with latest call status';


-- ----------------------------------------------------------------
-- VIEW: Alumni profiles with their latest call status
-- Used by: Alumni page table
-- ----------------------------------------------------------------
CREATE OR REPLACE VIEW admin.view_alumni_profiles AS
SELECT
    p.id,
    p.phone_number,
    p.name,
    p.graduation_year,
    p.degree,
    p.employment_status,
    p.organization,
    p.designation,
    p.higher_studies,
    p.salary_range,
    p.willing_to_mentor,
    latest_call.call_id,
    latest_call.status   AS last_call_status,
    latest_call.started_at AS last_called_at,
    latest_call.attempt_number,
    p.created_at
FROM alumni.profiles p
LEFT JOIN LATERAL (
    SELECT call_id, status, started_at, attempt_number
    FROM alumni_call.calls
    WHERE alumni_id = p.id
    ORDER BY started_at DESC
    LIMIT 1
) latest_call ON TRUE
ORDER BY p.created_at DESC;

COMMENT ON VIEW admin.view_alumni_profiles IS 'Alumni profiles joined with latest call status';
