-- =============================================================
-- FILE: 07_seed_data.sql
-- PURPOSE: Insert sample data for development and testing
-- Run AFTER 06_roles.sql
-- WARNING: Only use this in development — not in production
-- =============================================================

-- ----------------------------------------------------------------
-- Create a default super admin user
-- Password: Admin@12345 (hashed with bcrypt — replace in production)
-- ----------------------------------------------------------------
INSERT INTO admin.users (full_name, email, hashed_password, role_id)
VALUES (
    'Super Admin',
    'admin@college.edu',
    -- This is bcrypt hash of 'Admin@12345'
    -- In your FastAPI code, use passlib to generate this
    '$2b$12$KIXqP7P2jZ1K0jHk5Yq.AuWwnkRovqKPZLiQJmV1mWb.lp1W6iFcm',
    (SELECT id FROM admin.roles WHERE role_name = 'super_admin')
)
ON CONFLICT (email) DO NOTHING;


-- ----------------------------------------------------------------
-- Sample admission enquiries
-- ----------------------------------------------------------------
INSERT INTO admission.enquiries (
    phone_number, name, email, entrance_rank, marks_12th,
    board, preferred_course, alternate_course,
    student_category, eligible, status, follow_up_required
) VALUES
    ('+919876543201', 'Arjun Sharma',   'arjun@email.com',   1200, 92.5, 'CBSE',       'Computer Science',      'Information Technology',  'General', TRUE,  'contacted',    FALSE),
    ('+919876543202', 'Priya Nair',     'priya@email.com',   2800, 85.0, 'State Board', 'Electronics',           'Computer Science',        'OBC',     TRUE,  'pending',      TRUE),
    ('+919876543203', 'Rahul Verma',    NULL,                4500, 78.3, 'CBSE',       'Mechanical Engineering', NULL,                      'General', FALSE, 'not_interested',FALSE),
    ('+919876543204', 'Sneha Patel',    'sneha@email.com',   650,  96.0, 'CBSE',       'Computer Science',      'Electronics',             'EWS',     TRUE,  'enrolled',     FALSE),
    ('+919876543205', 'Mohammed Khan',  NULL,                3200, 82.1, 'ICSE',       'Civil Engineering',      NULL,                      'OBC',     TRUE,  'follow_up',    TRUE)
ON CONFLICT DO NOTHING;


-- ----------------------------------------------------------------
-- Sample admission calls
-- ----------------------------------------------------------------
WITH e1 AS (SELECT id FROM admission.enquiries WHERE phone_number = '+919876543201'),
     e2 AS (SELECT id FROM admission.enquiries WHERE phone_number = '+919876543202'),
     e3 AS (SELECT id FROM admission.enquiries WHERE phone_number = '+919876543203')
INSERT INTO admission_call.calls (
    call_id, twilio_sid, phone_number, enquiry_id,
    status, attempt_number, started_at, ended_at, duration_seconds
)
VALUES
    ('adm_call_001', 'CA111111111', '+919876543201', (SELECT id FROM e1), 'completed', 1, NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days' + INTERVAL '4 minutes', 240),
    ('adm_call_002', 'CA222222222', '+919876543202', (SELECT id FROM e2), 'completed', 1, NOW() - INTERVAL '1 day',  NOW() - INTERVAL '1 day'  + INTERVAL '3 minutes', 180),
    ('adm_call_003', 'CA333333333', '+919876543203', (SELECT id FROM e3), 'unanswered',1, NOW() - INTERVAL '1 day',  NOW() - INTERVAL '1 day',                         NULL),
    ('adm_call_004', NULL,          '+919876543203', (SELECT id FROM e3), 'completed', 2, NOW() - INTERVAL '12 hours',NOW() - INTERVAL '12 hours' + INTERVAL '2 minutes',120)
ON CONFLICT (call_id) DO NOTHING;


-- ----------------------------------------------------------------
-- Sample transcripts for admission calls
-- ----------------------------------------------------------------
INSERT INTO admission_call.transcripts (call_id_ref, full_transcript, conversation_json, total_turns)
SELECT
    id,
    'System: Hello! This is ABC College admission helpline. May I know your name?
Caller: I am Arjun Sharma.
System: Thank you Arjun. What is your entrance examination rank?
Caller: My rank is 1200.
System: Great! What percentage did you score in 12th standard?
Caller: I scored 92.5 percent.
System: Which course are you interested in?
Caller: I am interested in Computer Science.
System: You are eligible for Computer Science. The annual fee is 4,50,000 rupees. We will send details to your email. Thank you!
Caller: Thank you.',
    '[
        {"speaker":"system","text":"Hello! This is ABC College admission helpline. May I know your name?","timestamp":"2026-12-13T10:00:00Z"},
        {"speaker":"caller","text":"I am Arjun Sharma.","timestamp":"2026-12-13T10:00:08Z"},
        {"speaker":"system","text":"Thank you Arjun. What is your entrance examination rank?","timestamp":"2026-12-13T10:00:10Z"},
        {"speaker":"caller","text":"My rank is 1200.","timestamp":"2026-12-13T10:00:18Z"},
        {"speaker":"system","text":"Great! What percentage did you score in 12th standard?","timestamp":"2026-12-13T10:00:20Z"},
        {"speaker":"caller","text":"I scored 92.5 percent.","timestamp":"2026-12-13T10:00:28Z"},
        {"speaker":"system","text":"Which course are you interested in?","timestamp":"2026-12-13T10:00:30Z"},
        {"speaker":"caller","text":"I am interested in Computer Science.","timestamp":"2026-12-13T10:00:40Z"},
        {"speaker":"system","text":"You are eligible for Computer Science. The annual fee is 4,50,000 rupees. We will send details to your email. Thank you!","timestamp":"2026-12-13T10:00:45Z"},
        {"speaker":"caller","text":"Thank you.","timestamp":"2026-12-13T10:00:55Z"}
    ]'::jsonb,
    10
FROM admission_call.calls
WHERE call_id = 'adm_call_001'
ON CONFLICT DO NOTHING;


-- ----------------------------------------------------------------
-- Sample alumni profiles
-- ----------------------------------------------------------------
INSERT INTO alumni.profiles (
    phone_number, name, email, graduation_year, degree,
    employment_status, organization, designation,
    higher_studies, salary_range, willing_to_mentor
) VALUES
    ('+919988776601', 'Kavya Reddy',    'kavya@techcorp.com', 2022, 'B.Tech Computer Science',      'employed',      'TCS',                   'Software Engineer',    FALSE, '5_10lpa',         TRUE),
    ('+919988776602', 'Aditya Kumar',   'aditya@gmail.com',   2021, 'B.Tech Electronics',           'employed',      'Infosys',               'Systems Analyst',      FALSE, '5_10lpa',         FALSE),
    ('+919988776603', 'Meera Joshi',    NULL,                 2020, 'B.Tech Computer Science',      'student',       NULL,                    NULL,                   TRUE,  NULL,              FALSE),
    ('+919988776604', 'Ravi Shankar',   'ravi@startup.io',    2019, 'B.Tech Mechanical Engineering', 'self_employed', 'RaviTech Solutions',    'Founder',              FALSE, '10_15lpa',        TRUE),
    ('+919988776605', 'Anjali Singh',   'anjali@wipro.com',   2023, 'B.Tech Computer Science',      'employed',      'Wipro',                 'Graduate Trainee',     FALSE, '3_5lpa',          FALSE)
ON CONFLICT DO NOTHING;


-- ----------------------------------------------------------------
-- Sample alumni calls
-- ----------------------------------------------------------------
WITH a1 AS (SELECT id FROM alumni.profiles WHERE phone_number = '+919988776601'),
     a2 AS (SELECT id FROM alumni.profiles WHERE phone_number = '+919988776602')
INSERT INTO alumni_call.calls (
    call_id, twilio_sid, phone_number, alumni_id,
    status, attempt_number, started_at, ended_at, duration_seconds
)
VALUES
    ('alm_call_001', 'CA444444444', '+919988776601', (SELECT id FROM a1), 'completed', 1, NOW() - INTERVAL '3 days', NOW() - INTERVAL '3 days' + INTERVAL '5 minutes', 300),
    ('alm_call_002', 'CA555555555', '+919988776602', (SELECT id FROM a2), 'completed', 1, NOW() - INTERVAL '2 days', NOW() - INTERVAL '2 days' + INTERVAL '4 minutes', 240)
ON CONFLICT (call_id) DO NOTHING;


-- Verify seed data
SELECT 'admission.enquiries'    AS table_name, COUNT(*) FROM admission.enquiries
UNION ALL
SELECT 'admission_call.calls',                  COUNT(*) FROM admission_call.calls
UNION ALL
SELECT 'alumni.profiles',                       COUNT(*) FROM alumni.profiles
UNION ALL
SELECT 'alumni_call.calls',                     COUNT(*) FROM alumni_call.calls
UNION ALL
SELECT 'admin.users',                           COUNT(*) FROM admin.users;
