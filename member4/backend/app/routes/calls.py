"""
routes/calls.py
---------------
API endpoints for call storage and retrieval.
These are called by Member 1 after each call completes.
"""
from datetime import datetime
from typing import Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select, func, or_
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.models.admission import AdmissionCall, AdmissionTranscript, AdmissionEnquiry
from app.models.alumni import AlumniCall, AlumniTranscript, AlumniProfile
from app.schemas.admission import (
    StoreCallRequest, StoreCallResponse,
    UpdateCallStatusRequest, CallHistoryResponse, CallHistoryItem,
)

router = APIRouter(prefix="/api/v1/calls", tags=["Calls"])


# ----------------------------------------------------------------
# POST /api/v1/calls/store
# Member 1 sends call data here after every call
# ----------------------------------------------------------------
@router.post("/store", response_model=StoreCallResponse, summary="Store a completed call record")
async def store_call(payload: StoreCallRequest, db: AsyncSession = Depends(get_db)):
    """
    Receives full call data from Member 1 and stores it in the
    correct schema (admission_call or alumni_call) based on category.
    If collected_data is provided, it also creates the enquiry/profile row.
    """
    if payload.category == "admission":
        # Create or update enquiry if collected_data is present
        enquiry_id = None
        if payload.collected_data:
            enquiry = AdmissionEnquiry(
                phone_number        = payload.phone_number,
                name                = payload.collected_data.get("name"),
                email               = payload.collected_data.get("email"),
                entrance_rank       = payload.collected_data.get("rank") or payload.collected_data.get("entrance_rank"),
                marks_12th          = payload.collected_data.get("marks") or payload.collected_data.get("marks_12th"),
                preferred_course    = payload.collected_data.get("preferred_course"),
                student_category    = payload.collected_data.get("category"),
                eligible            = payload.collected_data.get("eligible"),
                questions_asked     = payload.collected_data.get("questions_asked"),
                follow_up_required  = payload.follow_up_required,
                status              = "contacted",
            )
            db.add(enquiry)
            await db.flush()  # Get the UUID before committing
            enquiry_id = enquiry.id

        # Create the call record
        call = AdmissionCall(
            call_id             = payload.call_id,
            twilio_sid          = payload.twilio_sid,
            phone_number        = payload.phone_number,
            enquiry_id          = enquiry_id,
            status              = payload.status,
            started_at          = payload.started_at,
            ended_at            = payload.ended_at,
            duration_seconds    = payload.duration_seconds,
            recording_url       = payload.recording_url,
            follow_up_required  = payload.follow_up_required,
            notes               = payload.notes,
        )
        db.add(call)
        await db.flush()

        # Store transcript if provided
        if payload.transcript or payload.conversation_json:
            turns = len(payload.conversation_json) if payload.conversation_json else 0
            transcript = AdmissionTranscript(
                call_id_ref         = call.id,
                full_transcript     = payload.transcript,
                conversation_json   = payload.conversation_json,
                total_turns         = turns,
            )
            db.add(transcript)

    elif payload.category == "alumni":
        alumni_id = None
        if payload.collected_data:
            profile = AlumniProfile(
                phone_number        = payload.phone_number,
                name                = payload.collected_data.get("name"),
                email               = payload.collected_data.get("email"),
                graduation_year     = payload.collected_data.get("graduation_year"),
                degree              = payload.collected_data.get("degree"),
                employment_status   = payload.collected_data.get("employment_status"),
                organization        = payload.collected_data.get("organization"),
                designation         = payload.collected_data.get("designation"),
                higher_studies      = payload.collected_data.get("higher_studies"),
                salary_range        = payload.collected_data.get("salary_range"),
                willing_to_mentor   = payload.collected_data.get("willing_to_mentor", False),
            )
            db.add(profile)
            await db.flush()
            alumni_id = profile.id

        call = AlumniCall(
            call_id             = payload.call_id,
            twilio_sid          = payload.twilio_sid,
            phone_number        = payload.phone_number,
            alumni_id           = alumni_id,
            status              = payload.status,
            started_at          = payload.started_at,
            ended_at            = payload.ended_at,
            duration_seconds    = payload.duration_seconds,
            recording_url       = payload.recording_url,
            follow_up_required  = payload.follow_up_required,
            notes               = payload.notes,
        )
        db.add(call)
        await db.flush()

        if payload.transcript or payload.conversation_json:
            turns = len(payload.conversation_json) if payload.conversation_json else 0
            transcript = AlumniTranscript(
                call_id_ref         = call.id,
                full_transcript     = payload.transcript,
                conversation_json   = payload.conversation_json,
                total_turns         = turns,
            )
            db.add(transcript)
    else:
        raise HTTPException(status_code=400, detail="category must be 'admission' or 'alumni'")

    return StoreCallResponse(call_id=payload.call_id, stored_at=datetime.utcnow())


# ----------------------------------------------------------------
# PATCH /api/v1/calls/{call_id}/status
# Member 1 updates status mid-call or when call ends
# ----------------------------------------------------------------
@router.patch("/{call_id}/status", summary="Update call status")
async def update_call_status(
    call_id: str,
    payload: UpdateCallStatusRequest,
    db: AsyncSession = Depends(get_db),
):
    # Try admission first
    result = await db.execute(
        select(AdmissionCall).where(AdmissionCall.call_id == call_id)
    )
    call = result.scalar_one_or_none()

    if call is None:
        result = await db.execute(
            select(AlumniCall).where(AlumniCall.call_id == call_id)
        )
        call = result.scalar_one_or_none()

    if call is None:
        raise HTTPException(status_code=404, detail=f"Call '{call_id}' not found")

    call.status = payload.status
    if payload.follow_up_required is not None:
        call.follow_up_required = payload.follow_up_required
    if payload.notes:
        call.notes = payload.notes

    return {"success": True, "message": f"Call {call_id} status updated to {payload.status}"}


# ----------------------------------------------------------------
# GET /api/v1/calls/history
# Dashboard fetches call list with filters and pagination
# ----------------------------------------------------------------
@router.get("/history", response_model=CallHistoryResponse, summary="Get paginated call history")
async def get_call_history(
    category:   Optional[str]  = Query(None, description="admission or alumni"),
    status:     Optional[str]  = Query(None),
    from_date:  Optional[datetime] = Query(None),
    to_date:    Optional[datetime] = Query(None),
    page:       int             = Query(1, ge=1),
    limit:      int             = Query(20, ge=1, le=100),
    db:         AsyncSession    = Depends(get_db),
):
    rows = []

    # -- Admission calls --
    if category in (None, "admission"):
        q = (
            select(
                AdmissionCall.call_id,
                AdmissionCall.phone_number,
                AdmissionCall.status,
                AdmissionCall.attempt_number,
                AdmissionCall.started_at,
                AdmissionCall.ended_at,
                AdmissionCall.duration_seconds,
                AdmissionCall.follow_up_required,
                AdmissionEnquiry.name.label("caller_name"),
            )
            .outerjoin(AdmissionEnquiry, AdmissionCall.enquiry_id == AdmissionEnquiry.id)
        )
        if status:
            q = q.where(AdmissionCall.status == status)
        if from_date:
            q = q.where(AdmissionCall.started_at >= from_date)
        if to_date:
            q = q.where(AdmissionCall.started_at <= to_date)

        result = await db.execute(q)
        for row in result.mappings().all():
            rows.append(CallHistoryItem(
                call_id=row["call_id"],
                category="admission",
                phone_number=row["phone_number"],
                caller_name=row["caller_name"],
                status=row["status"],
                attempt_number=row["attempt_number"],
                started_at=row["started_at"],
                ended_at=row["ended_at"],
                duration_seconds=row["duration_seconds"],
                follow_up_required=row["follow_up_required"],
            ))

    # -- Alumni calls --
    if category in (None, "alumni"):
        q = (
            select(
                AlumniCall.call_id,
                AlumniCall.phone_number,
                AlumniCall.status,
                AlumniCall.attempt_number,
                AlumniCall.started_at,
                AlumniCall.ended_at,
                AlumniCall.duration_seconds,
                AlumniCall.follow_up_required,
                AlumniProfile.name.label("caller_name"),
            )
            .outerjoin(AlumniProfile, AlumniCall.alumni_id == AlumniProfile.id)
        )
        if status:
            q = q.where(AlumniCall.status == status)
        if from_date:
            q = q.where(AlumniCall.started_at >= from_date)
        if to_date:
            q = q.where(AlumniCall.started_at <= to_date)

        result = await db.execute(q)
        for row in result.mappings().all():
            rows.append(CallHistoryItem(
                call_id=row["call_id"],
                category="alumni",
                phone_number=row["phone_number"],
                caller_name=row["caller_name"],
                status=row["status"],
                attempt_number=row["attempt_number"],
                started_at=row["started_at"],
                ended_at=row["ended_at"],
                duration_seconds=row["duration_seconds"],
                follow_up_required=row["follow_up_required"],
            ))

    # Sort by started_at descending
    rows.sort(key=lambda r: r.started_at or datetime.min, reverse=True)

    total = len(rows)
    start = (page - 1) * limit
    end   = start + limit
    pages = (total + limit - 1) // limit

    return CallHistoryResponse(
        calls=rows[start:end],
        page=page,
        limit=limit,
        total=total,
        pages=pages,
    )


# ----------------------------------------------------------------
# GET /api/v1/calls/{call_id}/transcript
# Dashboard fetches transcript for a specific call
# ----------------------------------------------------------------
@router.get("/{call_id}/transcript", summary="Get conversation transcript for a call")
async def get_transcript(call_id: str, db: AsyncSession = Depends(get_db)):
    # Try admission first
    result = await db.execute(
        select(AdmissionCall).where(AdmissionCall.call_id == call_id)
    )
    adm_call = result.scalar_one_or_none()

    if adm_call:
        result = await db.execute(
            select(AdmissionTranscript).where(AdmissionTranscript.call_id_ref == adm_call.id)
        )
        t = result.scalar_one_or_none()
        if t is None:
            raise HTTPException(status_code=404, detail="No transcript for this call yet")
        return {
            "call_id": call_id,
            "category": "admission",
            "full_transcript": t.full_transcript,
            "conversation": t.conversation_json,
            "total_turns": t.total_turns,
        }

    # Try alumni
    result = await db.execute(
        select(AlumniCall).where(AlumniCall.call_id == call_id)
    )
    alm_call = result.scalar_one_or_none()

    if alm_call:
        result = await db.execute(
            select(AlumniTranscript).where(AlumniTranscript.call_id_ref == alm_call.id)
        )
        t = result.scalar_one_or_none()
        if t is None:
            raise HTTPException(status_code=404, detail="No transcript for this call yet")
        return {
            "call_id": call_id,
            "category": "alumni",
            "full_transcript": t.full_transcript,
            "conversation": t.conversation_json,
            "total_turns": t.total_turns,
        }

    raise HTTPException(status_code=404, detail=f"Call '{call_id}' not found")
