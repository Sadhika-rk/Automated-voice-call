"""
schemas/admission.py
--------------------
Pydantic schemas: define what data comes IN (request body)
and what goes OUT (response body) for admission endpoints.
"""
from __future__ import annotations
from uuid import UUID
from datetime import datetime
from typing import Optional, List, Any
from pydantic import BaseModel, Field


# ----------------------------------------------------------------
# Request body: Member 1 calls POST /api/v1/calls/store
# ----------------------------------------------------------------
class StoreCallRequest(BaseModel):
    call_id:            str                 = Field(..., description="Unique call ID from Member 1")
    twilio_sid:         Optional[str]       = None
    phone_number:       str                 = Field(..., description="E.164 format: +919876543210")
    category:           str                 = Field(..., description="'admission' or 'alumni'")
    status:             str                 = Field(..., description="completed, failed, unanswered, etc.")
    started_at:         Optional[datetime]  = None
    ended_at:           Optional[datetime]  = None
    duration_seconds:   Optional[int]       = None
    recording_url:      Optional[str]       = None
    transcript:         Optional[str]       = None
    conversation_json:  Optional[List[Any]] = None
    follow_up_required: bool                = False
    notes:              Optional[str]       = None
    # Data collected from the caller (passed alongside the call record)
    collected_data:     Optional[dict]      = None


class StoreCallResponse(BaseModel):
    call_id:    str
    stored_at:  datetime


# ----------------------------------------------------------------
# Request body: Member 1 calls POST /api/v1/responses/admission
# ----------------------------------------------------------------
class StoreAdmissionResponse(BaseModel):
    call_id:            str                     = Field(..., description="Same call_id used in StoreCallRequest")
    phone_number:       str
    name:               Optional[str]           = None
    email:              Optional[str]           = None
    entrance_rank:      Optional[int]           = None
    marks_12th:         Optional[float]         = None
    board:              Optional[str]           = None
    preferred_course:   Optional[str]           = None
    alternate_course:   Optional[str]           = None
    student_category:   Optional[str]           = None
    eligible:           Optional[bool]          = None
    questions_asked:    Optional[List[str]]     = None
    follow_up_required: bool                    = False
    follow_up_notes:    Optional[str]           = None


class AdmissionResponseOut(BaseModel):
    response_id:    UUID
    call_id:        str
    created_at:     datetime

    class Config:
        from_attributes = True


# ----------------------------------------------------------------
# PATCH /api/v1/calls/{call_id}/status
# ----------------------------------------------------------------
class UpdateCallStatusRequest(BaseModel):
    status:             str
    follow_up_required: Optional[bool]  = None
    notes:              Optional[str]   = None


# ----------------------------------------------------------------
# GET /api/v1/calls/history response items
# ----------------------------------------------------------------
class CallHistoryItem(BaseModel):
    call_id:            str
    category:           str
    phone_number:       str
    caller_name:        Optional[str]       = None
    status:             str
    attempt_number:     int
    started_at:         Optional[datetime]
    ended_at:           Optional[datetime]
    duration_seconds:   Optional[int]
    follow_up_required: bool

    class Config:
        from_attributes = True


class CallHistoryResponse(BaseModel):
    calls:  List[CallHistoryItem]
    page:   int
    limit:  int
    total:  int
    pages:  int
