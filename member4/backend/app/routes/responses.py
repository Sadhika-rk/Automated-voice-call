"""
routes/responses.py
-------------------
Endpoints for storing admission and alumni responses separately.
Member 1 can call /responses/admission or /responses/alumni
to update an existing enquiry/profile with more data.
"""
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.database import get_db
from app.models.admission import AdmissionCall, AdmissionEnquiry
from app.models.alumni import AlumniCall, AlumniProfile
from app.schemas.admission import StoreAdmissionResponse, AdmissionResponseOut
from app.schemas.alumni import StoreAlumniResponse, AlumniResponseOut

router = APIRouter(prefix="/api/v1/responses", tags=["Responses"])


@router.post("/admission", summary="Store or update admission response data")
async def store_admission_response(
    payload: StoreAdmissionResponse,
    db: AsyncSession = Depends(get_db),
):
    """
    Called by Member 1 to save the structured data extracted from an admission call.
    Looks up the call by call_id and updates or creates the linked enquiry record.
    """
    # Find the admission call
    result = await db.execute(
        select(AdmissionCall).where(AdmissionCall.call_id == payload.call_id)
    )
    call = result.scalar_one_or_none()
    if call is None:
        raise HTTPException(
            status_code=404,
            detail=f"Admission call '{payload.call_id}' not found. Store the call first via POST /calls/store"
        )

    if call.enquiry_id:
        # Update existing enquiry
        result = await db.execute(
            select(AdmissionEnquiry).where(AdmissionEnquiry.id == call.enquiry_id)
        )
        enquiry = result.scalar_one_or_none()
        if enquiry:
            if payload.name:            enquiry.name            = payload.name
            if payload.email:           enquiry.email           = payload.email
            if payload.entrance_rank:   enquiry.entrance_rank   = payload.entrance_rank
            if payload.marks_12th:      enquiry.marks_12th      = payload.marks_12th
            if payload.board:           enquiry.board           = payload.board
            if payload.preferred_course: enquiry.preferred_course = payload.preferred_course
            if payload.alternate_course: enquiry.alternate_course = payload.alternate_course
            if payload.student_category: enquiry.student_category = payload.student_category
            if payload.eligible is not None: enquiry.eligible   = payload.eligible
            if payload.questions_asked: enquiry.questions_asked = payload.questions_asked
            enquiry.follow_up_required  = payload.follow_up_required
            if payload.follow_up_notes: enquiry.follow_up_notes = payload.follow_up_notes
    else:
        # Create new enquiry and link it
        enquiry = AdmissionEnquiry(
            phone_number        = payload.phone_number,
            name                = payload.name,
            email               = payload.email,
            entrance_rank       = payload.entrance_rank,
            marks_12th          = payload.marks_12th,
            board               = payload.board,
            preferred_course    = payload.preferred_course,
            alternate_course    = payload.alternate_course,
            student_category    = payload.student_category,
            eligible            = payload.eligible,
            questions_asked     = payload.questions_asked,
            follow_up_required  = payload.follow_up_required,
            follow_up_notes     = payload.follow_up_notes,
            status              = "contacted",
        )
        db.add(enquiry)
        await db.flush()
        call.enquiry_id = enquiry.id

    return {
        "success": True,
        "data": {
            "response_id": str(enquiry.id),
            "call_id": payload.call_id,
            "created_at": datetime.utcnow().isoformat(),
        }
    }


@router.post("/alumni", summary="Store or update alumni response data")
async def store_alumni_response(
    payload: StoreAlumniResponse,
    db: AsyncSession = Depends(get_db),
):
    """
    Called by Member 1 to save the structured data extracted from an alumni call.
    """
    result = await db.execute(
        select(AlumniCall).where(AlumniCall.call_id == payload.call_id)
    )
    call = result.scalar_one_or_none()
    if call is None:
        raise HTTPException(
            status_code=404,
            detail=f"Alumni call '{payload.call_id}' not found. Store the call first via POST /calls/store"
        )

    if call.alumni_id:
        result = await db.execute(
            select(AlumniProfile).where(AlumniProfile.id == call.alumni_id)
        )
        profile = result.scalar_one_or_none()
        if profile:
            if payload.name:                        profile.name = payload.name
            if payload.email:                       profile.email = payload.email
            if payload.graduation_year:             profile.graduation_year = payload.graduation_year
            if payload.degree:                      profile.degree = payload.degree
            if payload.specialization:              profile.specialization = payload.specialization
            if payload.employment_status:           profile.employment_status = payload.employment_status
            if payload.organization:                profile.organization = payload.organization
            if payload.designation:                 profile.designation = payload.designation
            if payload.work_location:               profile.work_location = payload.work_location
            if payload.higher_studies is not None:  profile.higher_studies = payload.higher_studies
            if payload.higher_studies_institution:  profile.higher_studies_institution = payload.higher_studies_institution
            if payload.higher_studies_degree:       profile.higher_studies_degree = payload.higher_studies_degree
            if payload.higher_studies_country:      profile.higher_studies_country = payload.higher_studies_country
            if payload.salary_range:                profile.salary_range = payload.salary_range
            profile.willing_to_mentor = payload.willing_to_mentor
            if payload.linkedin_profile:            profile.linkedin_profile = payload.linkedin_profile
    else:
        profile = AlumniProfile(
            phone_number                = payload.phone_number,
            name                        = payload.name,
            email                       = payload.email,
            graduation_year             = payload.graduation_year,
            degree                      = payload.degree,
            specialization              = payload.specialization,
            employment_status           = payload.employment_status,
            organization                = payload.organization,
            designation                 = payload.designation,
            work_location               = payload.work_location,
            higher_studies              = payload.higher_studies,
            higher_studies_institution  = payload.higher_studies_institution,
            higher_studies_degree       = payload.higher_studies_degree,
            higher_studies_country      = payload.higher_studies_country,
            salary_range                = payload.salary_range,
            willing_to_mentor           = payload.willing_to_mentor,
            linkedin_profile            = payload.linkedin_profile,
        )
        db.add(profile)
        await db.flush()
        call.alumni_id = profile.id

    return {
        "success": True,
        "data": {
            "response_id": str(profile.id),
            "call_id": payload.call_id,
            "created_at": datetime.utcnow().isoformat(),
        }
    }
