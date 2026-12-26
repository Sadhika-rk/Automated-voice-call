"""
Pydantic request and response schemas for the Knowledge Base API.
All schemas follow the standard response envelope defined in api_contracts.md.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, field_validator


# ---------------------------------------------------------------------------
# Shared / envelope
# ---------------------------------------------------------------------------

def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


class StandardResponse(BaseModel):
    """Standard envelope used in every API response."""
    success: bool
    data: Optional[Any] = None
    message: Optional[str] = None
    timestamp: str = Field(default_factory=_now_iso)


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Optional[Dict] = None


class ErrorResponse(BaseModel):
    success: bool = False
    error: ErrorDetail
    timestamp: str = Field(default_factory=_now_iso)


# ---------------------------------------------------------------------------
# QA — /qa/answer
# ---------------------------------------------------------------------------

class AnswerRequest(BaseModel):
    """Request body for POST /qa/answer (matches api_contracts.md § 3.1)."""
    question: str = Field(..., min_length=3, max_length=500,
                          description="The question to answer")
    category: str = Field(..., description="'admission' or 'alumni'")
    context: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Optional context such as preferred_course, entrance_rank, marks_12th"
    )
    filters: Optional[Dict[str, Any]] = Field(
        default_factory=dict,
        description="Optional filters such as year"
    )

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        if v not in ("admission", "alumni"):
            raise ValueError("category must be 'admission' or 'alumni'")
        return v


class AnswerData(BaseModel):
    answer: str
    confidence: float
    sources: List[Dict[str, str]] = []
    related_questions: List[str] = []


# ---------------------------------------------------------------------------
# Eligibility — /qa/eligibility
# ---------------------------------------------------------------------------

class EligibilityRequest(BaseModel):
    """Request body for POST /qa/eligibility (matches api_contracts.md § 3.2)."""
    rank: int = Field(..., ge=1, description="Entrance examination rank")
    marks_12th: float = Field(..., ge=0.0, le=100.0,
                              description="Percentage marks in 12th standard")
    category: str = Field(
        default="General",
        description="Student category: General / OBC / SC / ST"
    )
    preferred_course: str = Field(..., min_length=2,
                                  description="Preferred course name or code")

    @field_validator("category")
    @classmethod
    def validate_student_category(cls, v: str) -> str:
        allowed = {"General", "OBC", "SC", "ST"}
        if v.upper() not in {a.upper() for a in allowed}:
            raise ValueError(f"category must be one of {allowed}")
        # Normalise capitalisation
        for a in allowed:
            if v.upper() == a.upper():
                return a
        return v


class EligibilityData(BaseModel):
    eligible: bool
    eligibility_status: str
    cutoff_rank: Optional[int]
    min_marks_required: Optional[float] = None
    message: str
    next_steps: List[str] = []
    course: Optional[Dict] = None
    scholarship_eligible: List[Dict] = []


# ---------------------------------------------------------------------------
# Courses — /qa/courses/{course_name}
# ---------------------------------------------------------------------------

class CourseData(BaseModel):
    course_name: str
    full_name: str
    duration: str
    eligibility: Dict
    fee_per_year: int
    fee_breakdown: Optional[Dict] = None
    seats: int
    description: str
    specializations: List[str] = []
    career_prospects: List[str] = []
    placement_avg_lpa: Optional[float] = None
    placement_top_lpa: Optional[float] = None
    top_recruiters: List[str] = []


# ---------------------------------------------------------------------------
# Search — /qa/search
# ---------------------------------------------------------------------------

class SearchRequest(BaseModel):
    """Request body for POST /qa/search (matches api_contracts.md § 3.4)."""
    query: str = Field(..., min_length=2, max_length=300)
    category: str = Field(..., description="'admission' or 'alumni'")
    limit: int = Field(default=5, ge=1, le=20)

    @field_validator("category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        if v not in ("admission", "alumni"):
            raise ValueError("category must be 'admission' or 'alumni'")
        return v


class SearchResult(BaseModel):
    id: str
    title: str
    content: str
    topic: str
    relevance: float


class SearchData(BaseModel):
    results: List[SearchResult]
    total: int


# ---------------------------------------------------------------------------
# Scholarships — /qa/scholarships
# ---------------------------------------------------------------------------

class ScholarshipData(BaseModel):
    id: str
    name: str
    type: str
    benefit: str
    benefit_percentage: Optional[float] = None
    description: str
    renewable: bool = True
    renewal_criteria: Optional[str] = None
    eligibility_criteria: Dict = {}


# ---------------------------------------------------------------------------
# Health — /health
# ---------------------------------------------------------------------------

class HealthData(BaseModel):
    status: str
    service: str
    version: str
    vector_store: str
    documents_loaded: Dict[str, int]
