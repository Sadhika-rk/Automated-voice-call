"""
schemas/dashboard.py
--------------------
Pydantic schemas for the admin dashboard endpoints.
"""
from __future__ import annotations
from typing import Optional
from pydantic import BaseModel


class DashboardStats(BaseModel):
    # Admission stats
    admission_total:        int
    admission_completed:    int
    admission_failed:       int
    admission_unanswered:   int
    admission_in_progress:  int
    admission_needs_followup: int
    admission_avg_duration: Optional[int]

    # Alumni stats
    alumni_total:           int
    alumni_completed:       int
    alumni_failed:          int
    alumni_unanswered:      int
    alumni_in_progress:     int
    alumni_needs_followup:  int
    alumni_avg_duration:    Optional[int]

    # Combined
    grand_total_calls:      int
    grand_total_completed:  int


class LoginRequest(BaseModel):
    email:    str
    password: str


class LoginResponse(BaseModel):
    access_token:   str
    token_type:     str = "bearer"
    user_name:      str
    role:           str
    expires_in:     int     # minutes
