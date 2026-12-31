-- =============================================================
-- FILE: 01_schemas.sql
-- PURPOSE: Create the 6 schemas for the Voice Automation System
-- RUN THIS FIRST before any other SQL file
-- Author: saban199 (Member 4)
-- =============================================================

-- Make sure you are connected to: voice_automation_db

-- Drop schemas if they exist (useful for resetting during development)
-- WARNING: This deletes everything inside the schema
-- DROP SCHEMA IF EXISTS admission CASCADE;
-- DROP SCHEMA IF EXISTS admission_call CASCADE;
-- DROP SCHEMA IF EXISTS alumni CASCADE;
-- DROP SCHEMA IF EXISTS alumni_call CASCADE;
-- DROP SCHEMA IF EXISTS admin CASCADE;
-- DROP SCHEMA IF EXISTS audit CASCADE;

-- Create all 6 schemas
CREATE SCHEMA IF NOT EXISTS admission;
CREATE SCHEMA IF NOT EXISTS admission_call;
CREATE SCHEMA IF NOT EXISTS alumni;
CREATE SCHEMA IF NOT EXISTS alumni_call;
CREATE SCHEMA IF NOT EXISTS admin;
CREATE SCHEMA IF NOT EXISTS audit;

-- Add descriptions (useful for documentation)
COMMENT ON SCHEMA admission      IS 'Stores prospective student enquiry and profile data';
COMMENT ON SCHEMA admission_call IS 'Stores call records and transcripts for admission calls';
COMMENT ON SCHEMA alumni         IS 'Stores alumni profile and employment data';
COMMENT ON SCHEMA alumni_call    IS 'Stores call records and transcripts for alumni calls';
COMMENT ON SCHEMA admin          IS 'Admin users, roles, permissions, and sessions';
COMMENT ON SCHEMA audit          IS 'Automatic audit log of all data changes across the system';

-- Verify schemas were created
SELECT schema_name 
FROM information_schema.schemata 
WHERE schema_name IN ('admission','admission_call','alumni','alumni_call','admin','audit')
ORDER BY schema_name;
