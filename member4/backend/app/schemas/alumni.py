"""
schemas/alumni.py
-----------------
Pydantic schemas for alumni response endpoints.
"""
from __future__ import annotations
from uuid import UUID
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class StoreAlumniResponse(BaseModel):
    call_id:                    str
    phone_number:               str
    name:                       Optional[str]   = None
    email:                      Optional[str]   = None
    graduation_year:            Optional[int]   = None
    degree:                     Optional[str]   = None
    specialization:             Optional[str]   = None
    employment_status:          Optional[str]   = None
    organization:               Optional[str]   = None
    designation:                Optional[str]   = None
    work_location:              Optional[str]   = None
    higher_studies:             Optional[bool]  = None
    higher_studies_institution: Optional[str]   = None
    higher_studies_degree:      Optional[str]   = None
    higher_studies_country:     Optional[str]   = None
    salary_range:               Optional[str]   = None
    willing_to_mentor:          bool            = False
    linkedin_profile:           Optional[str]   = None


class AlumniResponseOut(BaseModel):
    response_id:    UUID
    call_id:        str
    created_at:     datetime

    class Config:
        from_attributes = True
