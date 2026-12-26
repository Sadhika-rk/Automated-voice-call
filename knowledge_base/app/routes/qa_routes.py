"""
QA Routes — /api/v1/qa/*
Member 3: Knowledge Base & QA API

Implements all endpoints defined in api_contracts.md § 3
"""

import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.config.settings import settings
from app.models.schemas import (
    AnswerRequest,
    CourseData,
    EligibilityRequest,
    SearchRequest,
    StandardResponse,
)
from app.services.knowledge_base_service import knowledge_base_service
from app.services.qa_service import qa_service
from app.services.vector_store import vector_store_manager
from app.utils.exceptions import (
    DocumentNotFoundException,
    EligibilityCheckException,
    KnowledgeBaseException,
)

logger = logging.getLogger(__name__)
router = APIRouter()
security = HTTPBearer(auto_error=False)


# ---------------------------------------------------------------------------
# Auth helper
# ---------------------------------------------------------------------------

def verify_api_key(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security),
) -> None:
    """Validate the Bearer API key on every request."""
    if credentials is None or credentials.credentials != settings.API_KEY:
        raise HTTPException(status_code=401, detail="Invalid or missing API key")


# ---------------------------------------------------------------------------
# POST /qa/answer
# ---------------------------------------------------------------------------

@router.post("/answer", response_model=StandardResponse)
async def answer_question(
    request: AnswerRequest,
    _: None = Depends(verify_api_key),
):
    """
    Answer an admission or alumni question using the knowledge base.

    - **question**: Natural-language question from the caller
    - **category**: `admission` or `alumni`
    - **context**: Optional dict with collected call data (preferred_course, entrance_rank, marks_12th …)
    - **filters**: Optional filters (year, etc.)
    """
    try:
        result = qa_service.answer_question(
            question=request.question,
            category=request.category,
            context=request.context,
            filters=request.filters,
        )
        return StandardResponse(
            success=True,
            data=result,
            message="Question answered successfully",
        )
    except KnowledgeBaseException as exc:
        logger.error(f"KB error answering question: {exc}")
        raise HTTPException(status_code=500, detail=str(exc))
    except Exception as exc:
        logger.error(f"Unexpected error in answer_question: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal error")


# ---------------------------------------------------------------------------
# POST /qa/eligibility
# ---------------------------------------------------------------------------

@router.post("/eligibility", response_model=StandardResponse)
async def check_eligibility(
    request: EligibilityRequest,
    _: None = Depends(verify_api_key),
):
    """
    Check if a student is eligible for a course based on entrance rank and 12th marks.

    - **rank**: Entrance examination rank
    - **marks_12th**: Percentage marks in 12th standard (0-100)
    - **category**: Student reservation category — General / OBC / SC / ST
    - **preferred_course**: Course name or code (e.g. "Computer Science", "CSE")
    """
    try:
        result = knowledge_base_service.check_eligibility(
            rank=request.rank,
            marks_12th=request.marks_12th,
            student_category=request.category,
            preferred_course=request.preferred_course,
        )
        return StandardResponse(
            success=True,
            data=result,
            message="Eligibility check completed",
        )
    except EligibilityCheckException as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    except Exception as exc:
        logger.error(f"Eligibility check error: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal error")


# ---------------------------------------------------------------------------
# GET /qa/courses
# ---------------------------------------------------------------------------

@router.get("/courses", response_model=StandardResponse)
async def list_courses(
    _: None = Depends(verify_api_key),
):
    """Return the list of all available B.Tech programs."""
    try:
        courses = knowledge_base_service.get_all_courses()
        summary = [
            {
                "code": c.get("code"),
                "name": c.get("name"),
                "full_name": c.get("full_name"),
                "duration": c.get("duration"),
                "total_seats": c.get("total_seats"),
                "fee_per_year": c.get("fee_per_year"),
                "placement_avg_lpa": c.get("placement_avg_lpa"),
            }
            for c in courses
        ]
        return StandardResponse(
            success=True,
            data={"courses": summary, "total": len(summary)},
            message="Courses retrieved successfully",
        )
    except Exception as exc:
        logger.error(f"Error listing courses: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal error")


# ---------------------------------------------------------------------------
# GET /qa/courses/{course_name}
# ---------------------------------------------------------------------------

@router.get("/courses/{course_name}", response_model=StandardResponse)
async def get_course(
    course_name: str,
    _: None = Depends(verify_api_key),
):
    """
    Retrieve full details for a specific course.

    **course_name** can be the short code (CSE, ECE, ME …) or the full name.
    """
    try:
        course = knowledge_base_service.get_course(course_name)
        if not course:
            raise HTTPException(
                status_code=404,
                detail=f"Course '{course_name}' not found",
            )

        fee_data = knowledge_base_service.get_course_fee(course_name) or {}

        data = {
            "course_name": course.get("name"),
            "full_name": course.get("full_name"),
            "degree": course.get("degree"),
            "duration": course.get("duration"),
            "total_seats": course.get("total_seats"),
            "description": course.get("description"),
            "eligibility": course.get("eligibility", {}),
            "fee_per_year": course.get("fee_per_year"),
            "fee_breakdown": fee_data.get("fee_breakdown", {}),
            "total_4_year_fee": fee_data.get("total_4_year"),
            "specializations": course.get("specializations", []),
            "career_prospects": course.get("career_prospects", []),
            "placement_avg_lpa": course.get("placement_avg_lpa"),
            "placement_top_lpa": course.get("placement_top_lpa"),
            "top_recruiters": course.get("top_recruiters", []),
        }
        return StandardResponse(
            success=True,
            data=data,
            message="Course details retrieved successfully",
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.error(f"Error getting course {course_name}: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal error")


# ---------------------------------------------------------------------------
# POST /qa/search
# ---------------------------------------------------------------------------

@router.post("/search", response_model=StandardResponse)
async def search_knowledge_base(
    request: SearchRequest,
    _: None = Depends(verify_api_key),
):
    """
    Semantic search across the knowledge base.

    Returns ranked document chunks most relevant to the query.
    """
    try:
        raw_results = vector_store_manager.search(
            query=request.query,
            category=request.category,
            top_k=request.limit,
        )
        results = [
            {
                "id": doc.get("id", ""),
                "title": doc.get("title", ""),
                "content": doc.get("content", ""),
                "topic": doc.get("topic", ""),
                "relevance": round(score, 3),
            }
            for doc, score in raw_results
        ]
        return StandardResponse(
            success=True,
            data={"results": results, "total": len(results)},
            message=f"Found {len(results)} results",
        )
    except Exception as exc:
        logger.error(f"Search error: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal error")


# ---------------------------------------------------------------------------
# GET /qa/scholarships
# ---------------------------------------------------------------------------

@router.get("/scholarships", response_model=StandardResponse)
async def list_scholarships(
    type: Optional[str] = Query(
        default=None,
        description="Filter by type: merit / government / need_based / sports",
    ),
    _: None = Depends(verify_api_key),
):
    """
    List all available scholarships.

    Optionally filter by **type** (merit, government, need_based, sports).
    """
    try:
        scholarships = knowledge_base_service.get_all_scholarships()
        if type:
            scholarships = [s for s in scholarships if s.get("type") == type]
        return StandardResponse(
            success=True,
            data={"scholarships": scholarships, "total": len(scholarships)},
            message="Scholarships retrieved successfully",
        )
    except Exception as exc:
        logger.error(f"Error listing scholarships: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal error")


# ---------------------------------------------------------------------------
# GET /qa/faq
# ---------------------------------------------------------------------------

@router.get("/faq", response_model=StandardResponse)
async def get_faq(
    category: str = Query(default="admission", description="'admission' or 'alumni'"),
    _: None = Depends(verify_api_key),
):
    """Return frequently asked questions for the given category."""
    if category not in ("admission", "alumni"):
        raise HTTPException(status_code=400, detail="category must be 'admission' or 'alumni'")
    try:
        faqs = knowledge_base_service.get_faq(category)
        return StandardResponse(
            success=True,
            data={"faqs": faqs, "total": len(faqs), "category": category},
            message="FAQs retrieved successfully",
        )
    except Exception as exc:
        logger.error(f"Error getting FAQ: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal error")


# ---------------------------------------------------------------------------
# GET /qa/college-info
# ---------------------------------------------------------------------------

@router.get("/college-info", response_model=StandardResponse)
async def get_college_info(
    _: None = Depends(verify_api_key),
):
    """Return general college information, facilities, and placement stats."""
    try:
        data = {
            "college": knowledge_base_service.get_college_info(),
            "facilities": knowledge_base_service.get_facilities(),
            "placements": knowledge_base_service.get_placement_info(),
            "admission_process": knowledge_base_service.get_admission_process(),
        }
        return StandardResponse(
            success=True,
            data=data,
            message="College info retrieved successfully",
        )
    except Exception as exc:
        logger.error(f"Error getting college info: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal error")


# ---------------------------------------------------------------------------
# GET /qa/alumni-info
# ---------------------------------------------------------------------------

@router.get("/alumni-info", response_model=StandardResponse)
async def get_alumni_info(
    _: None = Depends(verify_api_key),
):
    """Return alumni association details, benefits, and higher-studies guidance."""
    try:
        data = {
            "association": knowledge_base_service.get_alumni_info().get("alumni_association", {}),
            "benefits": knowledge_base_service.get_alumni_benefits(),
            "higher_studies": knowledge_base_service.get_higher_studies_info(),
            "career_services": knowledge_base_service.get_alumni_info().get("career_services", {}),
            "events": knowledge_base_service.get_alumni_info().get("annual_events", []),
        }
        return StandardResponse(
            success=True,
            data=data,
            message="Alumni info retrieved successfully",
        )
    except Exception as exc:
        logger.error(f"Error getting alumni info: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail="Internal error")


# ---------------------------------------------------------------------------
# POST /qa/rebuild-index  (admin utility)
# ---------------------------------------------------------------------------

@router.post("/rebuild-index", response_model=StandardResponse)
async def rebuild_index(
    category: str = Query(..., description="'admission' or 'alumni'"),
    _: None = Depends(verify_api_key),
):
    """
    Force-rebuild the FAISS vector index for a category from the JSON data files.
    Use after updating knowledge documents.
    """
    if category not in ("admission", "alumni"):
        raise HTTPException(status_code=400, detail="category must be 'admission' or 'alumni'")
    try:
        vector_store_manager.rebuild(category)
        return StandardResponse(
            success=True,
            data={"category": category},
            message=f"Index rebuilt for category '{category}'",
        )
    except Exception as exc:
        logger.error(f"Index rebuild error: {exc}", exc_info=True)
        raise HTTPException(status_code=500, detail=f"Rebuild failed: {exc}")
