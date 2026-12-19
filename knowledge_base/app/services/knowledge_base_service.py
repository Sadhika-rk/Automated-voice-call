"""
Knowledge Base Service
Loads structured JSON data (courses, fees, scholarships, general info, alumni info)
and exposes high-level query methods used by the QA and eligibility layers.
"""

from __future__ import annotations

import json
import logging
import os
from typing import Any, Dict, List, Optional

from app.config.settings import settings
from app.utils.exceptions import DocumentNotFoundException, KnowledgeBaseException

logger = logging.getLogger(__name__)


class KnowledgeBaseService:
    """
    Loads and indexes structured knowledge from JSON data files.

    Provides:
        - Course lookup and listing
        - Fee & scholarship retrieval
        - General admission / alumni info
        - FAQ lookup
    """

    def __init__(self):
        self._courses: List[Dict] = []
        self._fees_scholarships: Dict = {}
        self._general_info: Dict = {}
        self._alumni_info: Dict = {}
        self._course_index: Dict[str, Dict] = {}  # normalised name → course dict

    # ------------------------------------------------------------------
    # Startup
    # ------------------------------------------------------------------

    def load_data(self) -> None:
        """Load all JSON knowledge files from the data directory."""
        adm_dir = os.path.join(settings.DATA_DIR, "admission")
        alm_dir = os.path.join(settings.DATA_DIR, "alumni")

        self._courses = self._load_json(adm_dir, "courses.json") or []
        self._fees_scholarships = self._load_json(adm_dir, "fees_scholarships.json") or {}
        self._general_info = self._load_json(adm_dir, "general_info.json") or {}
        self._alumni_info = self._load_json(alm_dir, "alumni_info.json") or {}

        # Build course index keyed by normalised names and codes
        for course in self._courses:
            keys = {
                course.get("name", "").lower(),
                course.get("code", "").lower(),
                course.get("full_name", "").lower(),
                course.get("id", "").lower(),
            }
            for key in keys:
                if key:
                    self._course_index[key] = course

        logger.info(
            f"Knowledge base loaded: {len(self._courses)} courses, "
            f"{len(self._fees_scholarships.get('scholarships', []))} scholarships."
        )

    # ------------------------------------------------------------------
    # Course methods
    # ------------------------------------------------------------------

    def get_all_courses(self) -> List[Dict]:
        return self._courses

    def get_course(self, name: str) -> Optional[Dict]:
        """
        Return a course dict by name, code, or partial match.
        Returns None if not found.
        """
        key = name.strip().lower()
        if key in self._course_index:
            return self._course_index[key]

        # Partial match
        for stored_key, course in self._course_index.items():
            if key in stored_key or stored_key in key:
                return course

        return None

    def get_course_fee(self, course_name: str) -> Optional[Dict]:
        """Return fee breakdown for a course."""
        course = self.get_course(course_name)
        if not course:
            return None

        fee_data = self._fees_scholarships.get("fee_structure", {}).get("courses", {})
        # Try exact name from fee structure
        for fee_course_name, fee_detail in fee_data.items():
            if course.get("name", "").lower() in fee_course_name.lower():
                return {
                    "course_name": course["name"],
                    "annual_fee": fee_detail["annual_fee"],
                    "fee_breakdown": {k: v for k, v in fee_detail.items() if k != "annual_fee"},
                    "total_4_year": fee_detail["annual_fee"] * 4,
                }

        # Fallback to course object itself
        return {
            "course_name": course["name"],
            "annual_fee": course.get("fee_per_year", 0),
            "fee_breakdown": course.get("fee_breakdown", {}),
            "total_4_year": course.get("fee_per_year", 0) * 4,
        }

    # ------------------------------------------------------------------
    # Eligibility methods
    # ------------------------------------------------------------------

    def check_eligibility(
        self,
        rank: int,
        marks_12th: float,
        student_category: str,
        preferred_course: str,
    ) -> Dict:
        """
        Check whether a student is eligible for a course.

        Args:
            rank: Entrance examination rank (lower is better)
            marks_12th: Percentage marks in 12th standard
            student_category: General / OBC / SC / ST
            preferred_course: Course name or code

        Returns:
            Dict with keys: eligible, eligibility_status, cutoff_rank,
            message, next_steps, scholarship_eligible (list)
        """
        course = self.get_course(preferred_course)
        if not course:
            return {
                "eligible": False,
                "eligibility_status": "course_not_found",
                "cutoff_rank": None,
                "message": (
                    f"The course '{preferred_course}' was not found in our records. "
                    "Please check the course name and try again."
                ),
                "next_steps": ["Contact admissions office for available courses"],
                "scholarship_eligible": [],
            }

        criteria = course.get("eligibility", {})
        cat_key = f"max_rank_{student_category.lower()}"
        cutoff_rank = criteria.get(cat_key) or criteria.get("max_rank_general", 99999)
        min_marks = criteria.get("min_marks_12th", 60.0)

        rank_eligible = rank <= cutoff_rank
        marks_eligible = marks_12th >= min_marks

        eligible = rank_eligible and marks_eligible

        if eligible:
            status = "qualified"
            message = (
                f"Congratulations! You are eligible for admission to {course['full_name']}. "
                f"Your rank of {rank} is within the cutoff of {cutoff_rank} for {student_category} category, "
                f"and your 12th marks of {marks_12th}% meet the minimum requirement of {min_marks}%."
            )
            next_steps = [
                "Complete online application at abccollege.edu",
                "Upload required documents (10th, 12th marksheets, rank card, community certificate)",
                "Attend counselling on your allotted date",
                "Pay admission fee of 10,000 rupees to confirm your seat",
            ]
        elif not rank_eligible and not marks_eligible:
            status = "not_eligible"
            message = (
                f"Unfortunately, you do not meet the eligibility criteria for {course['full_name']}. "
                f"The cutoff rank for {student_category} category is {cutoff_rank} "
                f"(your rank: {rank}), and the minimum 12th marks required is {min_marks}% "
                f"(your marks: {marks_12th}%)."
            )
            next_steps = [
                "Consider applying to other programs with broader cutoffs",
                "Contact the admissions office for guidance on alternative options",
            ]
        elif not rank_eligible:
            status = "rank_not_eligible"
            message = (
                f"Your rank of {rank} exceeds the cutoff of {cutoff_rank} for "
                f"{student_category} category in {course['full_name']}. "
                f"However, your 12th marks of {marks_12th}% meet the academic requirement."
            )
            next_steps = [
                f"Consider courses with higher rank cutoffs",
                "Contact admissions office for waitlist information",
                "Explore other departments where your rank may qualify",
            ]
        else:  # marks not eligible
            status = "marks_not_eligible"
            message = (
                f"Your 12th marks of {marks_12th}% do not meet the minimum requirement of "
                f"{min_marks}% for {course['full_name']}. "
                f"Your rank of {rank} is within the cutoff for {student_category} category."
            )
            next_steps = [
                "Verify your marks certificate and re-check",
                "Contact admissions office for special consideration",
            ]

        # Determine scholarship eligibility
        scholarships_eligible = self._check_scholarship_eligibility(rank, marks_12th, student_category)

        return {
            "eligible": eligible,
            "eligibility_status": status,
            "cutoff_rank": cutoff_rank,
            "min_marks_required": min_marks,
            "message": message,
            "next_steps": next_steps,
            "course": {
                "name": course["name"],
                "full_name": course["full_name"],
                "fee_per_year": course.get("fee_per_year", 0),
                "total_seats": course.get("total_seats", 0),
            },
            "scholarship_eligible": scholarships_eligible,
        }

    def _check_scholarship_eligibility(
        self,
        rank: int,
        marks_12th: float,
        student_category: str,
    ) -> List[Dict]:
        """Return a list of scholarships the student qualifies for."""
        scholarships = self._fees_scholarships.get("scholarships", [])
        eligible_scholarships = []

        for sch in scholarships:
            criteria = sch.get("eligibility_criteria", {})

            # Merit-based
            if sch.get("type") == "merit":
                max_rank = criteria.get("max_rank", 0)
                min_marks = criteria.get("min_marks_12th", 0)
                if rank <= max_rank and marks_12th >= min_marks:
                    eligible_scholarships.append({
                        "name": sch["name"],
                        "benefit": sch["benefit"],
                        "description": sch["description"],
                    })

            # Government category-based
            elif sch.get("type") == "government":
                allowed_cats = [c.upper() for c in criteria.get("categories", [])]
                if student_category.upper() in allowed_cats:
                    eligible_scholarships.append({
                        "name": sch["name"],
                        "benefit": sch["benefit"],
                        "description": sch["description"],
                    })

            # Need-based
            elif sch.get("type") == "need_based":
                min_marks = criteria.get("min_marks_12th", 0)
                if marks_12th >= min_marks:
                    eligible_scholarships.append({
                        "name": sch["name"],
                        "benefit": sch["benefit"],
                        "description": sch["description"],
                    })

        return eligible_scholarships

    # ------------------------------------------------------------------
    # Scholarship methods
    # ------------------------------------------------------------------

    def get_all_scholarships(self) -> List[Dict]:
        return self._fees_scholarships.get("scholarships", [])

    def get_scholarships_for_rank(self, rank: int, marks_12th: float) -> List[Dict]:
        """Return scholarships a student might qualify for based on rank and marks alone."""
        return self._check_scholarship_eligibility(rank, marks_12th, "General")

    # ------------------------------------------------------------------
    # General info methods
    # ------------------------------------------------------------------

    def get_general_info(self) -> Dict:
        return self._general_info

    def get_college_info(self) -> Dict:
        return self._general_info.get("college", {})

    def get_facilities(self) -> Dict:
        return self._general_info.get("facilities", {})

    def get_placement_info(self) -> Dict:
        return self._general_info.get("placements", {})

    def get_admission_process(self) -> Dict:
        return self._general_info.get("admission_process", {})

    def get_faq(self, category: str = "admission") -> List[Dict]:
        if category == "alumni":
            return self._alumni_info.get("faq", [])
        return self._general_info.get("faq", [])

    # ------------------------------------------------------------------
    # Alumni info methods
    # ------------------------------------------------------------------

    def get_alumni_info(self) -> Dict:
        return self._alumni_info

    def get_alumni_benefits(self) -> List[str]:
        return self._alumni_info.get("alumni_benefits", [])

    def get_higher_studies_info(self) -> Dict:
        return self._alumni_info.get("higher_studies_guidance", {})

    # ------------------------------------------------------------------
    # Private helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _load_json(directory: str, filename: str) -> Any:
        path = os.path.join(directory, filename)
        if not os.path.exists(path):
            logger.warning(f"Data file not found: {path}")
            return None
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        logger.debug(f"Loaded: {path}")
        return data


# Global singleton
knowledge_base_service = KnowledgeBaseService()
