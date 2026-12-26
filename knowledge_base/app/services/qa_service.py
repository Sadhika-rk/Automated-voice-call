"""
QA Service
Combines FAISS semantic retrieval with structured knowledge to generate
concise, voice-friendly answers to admission and alumni questions.
"""

from __future__ import annotations

import logging
import re
from typing import Any, Dict, List, Optional, Tuple

from app.config.settings import settings
from app.services.knowledge_base_service import knowledge_base_service
from app.services.vector_store import vector_store_manager
from app.utils.exceptions import KnowledgeBaseException

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Topic classifiers — keyword lists used to route queries to specialist
# handlers before falling back to pure vector search.
# ---------------------------------------------------------------------------

_FEE_KEYWORDS = {
    "fee", "cost", "tuition", "charges", "amount", "pay", "payment",
    "how much", "price", "annual", "per year", "total fee",
}
_SCHOLARSHIP_KEYWORDS = {
    "scholarship", "waiver", "concession", "merit", "financial aid",
    "free", "discount", "incentive", "stipend",
}
_ELIGIBILITY_KEYWORDS = {
    "eligible", "eligibility", "qualify", "cutoff", "cut off",
    "criteria", "minimum marks", "can i join", "can i get",
}
_HOSTEL_KEYWORDS = {
    "hostel", "accommodation", "stay", "room", "dormitory", "boarding",
}
_PLACEMENT_KEYWORDS = {
    "placement", "job", "salary", "package", "campus", "recruitment",
    "career", "lpa", "company", "recruiter",
}
_COURSE_KEYWORDS = {
    "course", "branch", "program", "department", "subjects", "specialisation",
    "btech", "b.tech", "cse", "ece", "mechanical", "civil", "electrical",
}
_ADMISSION_PROCESS_KEYWORDS = {
    "how to apply", "apply", "admission process", "document", "counselling",
    "last date", "deadline", "register", "enrollment",
}
_LOAN_KEYWORDS = {
    "loan", "bank loan", "education loan", "finance", "emi", "borrow",
}
# Alumni specific
_HIGHER_STUDIES_KEYWORDS = {
    "higher studies", "mtech", "m.tech", "mba", "masters", "pg", "postgrad",
    "gate", "pursue", "continue education",
}
_ALUMNI_BENEFITS_KEYWORDS = {
    "benefit", "advantage", "perk", "alumni card", "library access",
    "networking", "event",
}
_TRANSCRIPT_KEYWORDS = {
    "transcript", "certificate", "degree", "duplicate", "mark sheet",
    "overseas", "abroad",
}


def _has_any(text: str, keyword_set: set) -> bool:
    text_lower = text.lower()
    return any(kw in text_lower for kw in keyword_set)


def _rupees(amount: int) -> str:
    """Format an integer as a human-friendly rupee string (lakhs)."""
    if amount >= 100000:
        lakhs = amount / 100000
        if lakhs == int(lakhs):
            return f"{int(lakhs)} lakh rupees"
        return f"{lakhs:.1f} lakh rupees"
    if amount >= 1000:
        return f"{amount // 1000} thousand rupees"
    return f"{amount} rupees"


# ---------------------------------------------------------------------------
# QAService
# ---------------------------------------------------------------------------

class QAService:
    """
    Answers admission and alumni questions.

    Strategy:
      1. Route to a specialist handler if the query matches known high-precision
         topics (fees, scholarships, eligibility, placements, hostel …).
      2. Fall back to FAISS semantic search + a simple extractive answer from
         the top-scoring document chunk.
    """

    # ------------------------------------------------------------------
    # Main entry point
    # ------------------------------------------------------------------

    def answer_question(
        self,
        question: str,
        category: str,
        context: Optional[Dict] = None,
        filters: Optional[Dict] = None,
    ) -> Dict:
        """
        Answer *question* for the given *category* (admission / alumni).

        Returns:
            {
                answer: str,
                confidence: float,
                sources: list[{document, topic}],
                related_questions: list[str],
            }
        """
        context = context or {}
        question = question.strip()

        logger.info(f"QA [{category}]: '{question}'")

        # Try specialist handlers first
        specialist = self._route_to_specialist(question, category, context)
        if specialist is not None:
            return specialist

        # Semantic search fallback
        return self._semantic_answer(question, category)

    # ------------------------------------------------------------------
    # Specialist handlers
    # ------------------------------------------------------------------

    def _route_to_specialist(
        self,
        question: str,
        category: str,
        context: Dict,
    ) -> Optional[Dict]:
        if category == "admission":
            if _has_any(question, _FEE_KEYWORDS):
                return self._answer_fee(question, context)
            if _has_any(question, _SCHOLARSHIP_KEYWORDS):
                return self._answer_scholarship(question, context)
            if _has_any(question, _ELIGIBILITY_KEYWORDS):
                return self._answer_eligibility(question, context)
            if _has_any(question, _HOSTEL_KEYWORDS):
                return self._answer_hostel()
            if _has_any(question, _PLACEMENT_KEYWORDS):
                return self._answer_placement(question, context)
            if _has_any(question, _LOAN_KEYWORDS):
                return self._answer_loan()
            if _has_any(question, _ADMISSION_PROCESS_KEYWORDS):
                return self._answer_admission_process()
            if _has_any(question, _COURSE_KEYWORDS):
                return self._answer_courses(question, context)
        else:  # alumni
            if _has_any(question, _HIGHER_STUDIES_KEYWORDS):
                return self._answer_higher_studies()
            if _has_any(question, _ALUMNI_BENEFITS_KEYWORDS):
                return self._answer_alumni_benefits()
            if _has_any(question, _TRANSCRIPT_KEYWORDS):
                return self._answer_transcript()
            if _has_any(question, _PLACEMENT_KEYWORDS):
                return self._answer_placement(question, {})

        return None

    # ---- Admission specialists ----------------------------------------

    def _answer_fee(self, question: str, context: Dict) -> Dict:
        course_name = context.get("preferred_course") or context.get("course")

        # Try to detect course from question
        if not course_name:
            course_name = self._detect_course_from_text(question)

        if course_name:
            fee_data = knowledge_base_service.get_course_fee(course_name)
            if fee_data:
                breakdown = fee_data["fee_breakdown"]
                hostel = breakdown.get("hostel_fee_per_year")
                hostel_note = (
                    f" Hostel fee is an additional {_rupees(hostel)} per year."
                    if hostel
                    else ""
                )
                answer = (
                    f"The annual fee for {fee_data['course_name']} is "
                    f"{_rupees(fee_data['annual_fee'])}. "
                    f"This includes tuition fee of {_rupees(breakdown.get('tuition_fee', 0))}, "
                    f"lab fee of {_rupees(breakdown.get('lab_fee', 0))}, "
                    f"library fee of {_rupees(breakdown.get('library_fee', 0))}, "
                    f"and other charges of {_rupees(breakdown.get('other_charges', 0))}."
                    f"{hostel_note}"
                    f" The total 4-year fee comes to approximately "
                    f"{_rupees(fee_data['total_4_year'])}."
                )
                return self._build_response(
                    answer, 0.95,
                    [{"document": "fee_structure_2025.json", "topic": "fees"}],
                    ["Are scholarships available?", "What is the hostel fee?", "Is education loan available?"],
                )

        # Generic fee overview
        courses = knowledge_base_service.get_all_courses()
        lines = [f"- {c['name']}: {_rupees(c['fee_per_year'])} per year" for c in courses]
        answer = (
            "Here is the annual fee structure for all B.Tech programs:\n"
            + "\n".join(lines)
            + "\nHostel fee is 1 lakh rupees per year. Education loans are available through our partner banks."
        )
        return self._build_response(
            answer, 0.88,
            [{"document": "fee_structure_2025.json", "topic": "fees"}],
            ["What scholarships are available?", "What is the hostel fee?"],
        )

    def _answer_scholarship(self, question: str, context: Dict) -> Dict:
        scholarships = knowledge_base_service.get_all_scholarships()
        if not scholarships:
            return self._not_found("scholarship information")

        # Summarise in voice-friendly format
        merit = [s for s in scholarships if s["type"] == "merit"]
        govt = [s for s in scholarships if s["type"] == "government"]
        need = [s for s in scholarships if s["type"] == "need_based"]

        lines = []
        for s in merit:
            lines.append(
                f"The {s['name']} provides {s['benefit']} "
                f"for students ranked within {s['eligibility_criteria'].get('max_rank', 'N/A')}."
            )
        for s in govt:
            cats = " and ".join(s["eligibility_criteria"].get("categories", []))
            lines.append(f"The {s['name']} is available for {cats} category students — {s['benefit']}.")
        for s in need:
            lines.append(f"Need-based financial aid provides {s['benefit']} for economically weaker students.")

        answer = (
            "We offer several scholarship programs. "
            + " ".join(lines[:4])  # limit to first 4 for voice
            + " For complete details, please visit our admissions office."
        )

        return self._build_response(
            answer, 0.93,
            [{"document": "scholarships_2025.json", "topic": "scholarships"}],
            ["What is the fee structure?", "Am I eligible for a scholarship?"],
        )

    def _answer_eligibility(self, question: str, context: Dict) -> Dict:
        course_name = context.get("preferred_course") or self._detect_course_from_text(question)
        rank = context.get("entrance_rank") or context.get("rank")
        marks = context.get("marks_12th") or context.get("marks")
        student_category = context.get("student_category", "General")

        if course_name and rank and marks:
            result = knowledge_base_service.check_eligibility(
                int(rank), float(marks), student_category, course_name
            )
            scholarships = result.get("scholarship_eligible", [])
            sch_note = ""
            if scholarships:
                sch_note = f" You also qualify for the {scholarships[0]['name']}."
            return self._build_response(
                result["message"] + sch_note,
                0.95 if result["eligible"] else 0.90,
                [{"document": "eligibility_criteria.json", "topic": "eligibility"}],
                result.get("next_steps", [])[:3],
            )

        # Generic eligibility info
        course = knowledge_base_service.get_course(course_name) if course_name else None
        if course:
            criteria = course.get("eligibility", {})
            answer = (
                f"For {course['name']}, you need a minimum of "
                f"{criteria.get('min_marks_12th', 60)}% in 12th standard "
                f"and an entrance rank within {criteria.get('max_rank_general', 'N/A')} "
                f"for General category, {criteria.get('max_rank_obc', 'N/A')} for OBC, "
                f"{criteria.get('max_rank_sc', 'N/A')} for SC, and "
                f"{criteria.get('max_rank_st', 'N/A')} for ST category."
            )
            return self._build_response(
                answer, 0.92,
                [{"document": "courses.json", "topic": "eligibility"}],
                ["What are the documents required?", "What is the admission process?"],
            )

        answer = (
            "Eligibility for B.Tech programs requires a minimum of 55 to 60% in 12th standard "
            "with Physics, Chemistry, and Mathematics. The rank cutoff varies by course — "
            "Computer Science requires a rank within 3000, ECE within 5000, "
            "Mechanical and Civil Engineering within 7000 to 10000, for General category."
        )
        return self._build_response(
            answer, 0.85,
            [{"document": "eligibility_criteria.json", "topic": "eligibility"}],
            ["Which course has the lowest cutoff?", "How do I apply?"],
        )

    def _answer_hostel(self) -> Dict:
        facilities = knowledge_base_service.get_facilities()
        hostel = facilities.get("hostel", {})
        answer = (
            f"Yes, hostel facilities are available on campus for both boys and girls. "
            f"The hostel fee is {_rupees(hostel.get('fee_per_year', 100000))} per year "
            f"which includes food, Wi-Fi, and all basic amenities. "
            f"Boys hostel capacity is {hostel.get('boys_capacity', 500)} students and "
            f"girls hostel capacity is {hostel.get('girls_capacity', 300)} students. "
            "Allotment is on a first-come, first-served basis."
        )
        return self._build_response(
            answer, 0.95,
            [{"document": "general_info.json", "topic": "hostel"}],
            ["What is the transport facility?", "What is the total fee including hostel?"],
        )

    def _answer_placement(self, question: str, context: Dict) -> Dict:
        placement = knowledge_base_service.get_placement_info()
        answer = (
            f"Our placement record is excellent with a {placement.get('placement_rate_percent', 92)}% placement rate. "
            f"The average package is {placement.get('average_package_lpa', 6.5)} LPA and the highest package is "
            f"{placement.get('highest_package_lpa', 25)} LPA. "
            f"Over {placement.get('companies_visited_2024', 150)} companies visited campus in 2024, "
            f"including {', '.join(placement.get('top_recruiters', [])[:5])} and many more. "
            "The college provides mandatory 6-month internships in the final year."
        )
        return self._build_response(
            answer, 0.93,
            [{"document": "placements_2024.json", "topic": "placements"}],
            ["What is the fee structure?", "Which course has the best placements?"],
        )

    def _answer_loan(self) -> Dict:
        loan = knowledge_base_service._fees_scholarships.get("loan_assistance", {})
        banks = ", ".join(loan.get("bank_tie_ups", []))
        answer = (
            f"Education loans are available through our tie-up banks: {banks}. "
            f"You can borrow up to {_rupees(loan.get('max_loan_amount', 1500000))}. "
            f"Collateral-free loans up to 7.5 lakhs are available under the government education loan scheme. "
            f"Interest rate is approximately {loan.get('interest_rate', '7-9% per annum')}. "
            "The loan has a moratorium period covering the entire course duration plus one year."
        )
        return self._build_response(
            answer, 0.92,
            [{"document": "fee_structure_2025.json", "topic": "education_loan"}],
            ["What is the annual fee?", "What scholarships are available?"],
        )

    def _answer_admission_process(self) -> Dict:
        process = knowledge_base_service.get_admission_process()
        steps = process.get("steps", [])
        dates = process.get("important_dates_2025", {})
        step_text = ". ".join([f"Step {i+1}: {s}" for i, s in enumerate(steps[:4])])
        answer = (
            f"Admission is based on the State Engineering Entrance Examination rank. "
            f"{step_text}. "
            f"The last date for admission is {dates.get('last_admission_date', 'July 31, 2025')}. "
            "Please ensure all documents are ready before counselling."
        )
        return self._build_response(
            answer, 0.93,
            [{"document": "general_info.json", "topic": "admission_process"}],
            ["What documents are required?", "When does the counselling start?"],
        )

    def _answer_courses(self, question: str, context: Dict) -> Dict:
        # If a specific course is asked about, return its details
        course_name = self._detect_course_from_text(question) or context.get("preferred_course")
        if course_name:
            course = knowledge_base_service.get_course(course_name)
            if course:
                specs = ", ".join(course.get("specializations", [])[:3])
                answer = (
                    f"{course['full_name']} is a {course['duration']} program with "
                    f"{course['total_seats']} seats. "
                    f"Specialisations include {specs}. "
                    f"Annual fee is {_rupees(course['fee_per_year'])}. "
                    f"Average placement package is {course.get('placement_avg_lpa', 'N/A')} LPA. "
                    f"Top recruiters include {', '.join(course.get('top_recruiters', [])[:3])}."
                )
                return self._build_response(
                    answer, 0.94,
                    [{"document": "courses.json", "topic": "course_info"}],
                    [f"What is the fee for {course['name']}?", "What are the eligibility criteria?"],
                )

        # List all courses
        courses = knowledge_base_service.get_all_courses()
        names = [f"{c['name']} ({c['total_seats']} seats)" for c in courses]
        answer = (
            "We offer five B.Tech programs: "
            + ", ".join(names)
            + ". All programs are 4 years in duration."
        )
        return self._build_response(
            answer, 0.90,
            [{"document": "courses.json", "topic": "course_list"}],
            ["What is the fee for Computer Science?", "Which course has the best placements?"],
        )

    # ---- Alumni specialists -------------------------------------------

    def _answer_higher_studies(self) -> Dict:
        hs = knowledge_base_service.get_higher_studies_info()
        mtech = hs.get("mtech_programs", {})
        mba = hs.get("mba_program", {})
        programs = ", ".join(mtech.get("programs", [])[:3])
        answer = (
            f"Alumni can pursue M.Tech programs at ABC College in {programs} and more. "
            f"Eligibility requires B.Tech with 60% aggregate and a valid GATE score. "
            f"GATE scholarship holders receive a stipend of 12,400 rupees per month. "
            f"An MBA in Technology Management is also available for {_rupees(mba.get('fee_per_year', 180000))} per year. "
            "Contact the admissions office for the latest intake details."
        )
        return self._build_response(
            answer, 0.92,
            [{"document": "alumni_info.json", "topic": "higher_studies"}],
            ["What is the GATE cutoff for M.Tech?", "How do I apply for M.Tech?"],
        )

    def _answer_alumni_benefits(self) -> Dict:
        benefits = knowledge_base_service.get_alumni_benefits()
        top_benefits = benefits[:5] if benefits else []
        answer = (
            "As a registered alumni member, you enjoy several benefits: "
            + "; ".join(top_benefits)
            + ". To register, visit alumni.abccollege.edu."
        )
        return self._build_response(
            answer, 0.90,
            [{"document": "alumni_info.json", "topic": "alumni_benefits"}],
            ["How do I register with the alumni association?", "When is the next alumni meet?"],
        )

    def _answer_transcript(self) -> Dict:
        answer = (
            "Transcripts for overseas applications can be requested online at alumni.abccollege.edu. "
            "Standard processing takes 7 to 10 working days. "
            "Express processing of 2 to 3 days is available for an additional fee. "
            "For a duplicate degree certificate, submit a written request to the Registrar "
            "along with an affidavit and a fee of 500 rupees."
        )
        return self._build_response(
            answer, 0.92,
            [{"document": "alumni_info.json", "topic": "transcripts"}],
            ["How do I update my contact details?", "How do I register with the alumni association?"],
        )

    # ------------------------------------------------------------------
    # Semantic fallback
    # ------------------------------------------------------------------

    def _semantic_answer(self, question: str, category: str) -> Dict:
        """Use FAISS vector search to find the best matching document chunk."""
        try:
            results = vector_store_manager.search(question, category, top_k=settings.TOP_K_RESULTS)
        except Exception as exc:
            logger.error(f"Vector search failed: {exc}")
            return self._not_found(question)

        if not results:
            return self._not_found(question)

        best_doc, best_conf = results[0]

        if best_conf < settings.MIN_CONFIDENCE:
            return self._not_found(question)

        answer = best_doc.get("content", "")
        # Truncate to voice-friendly length
        if len(answer) > settings.MAX_ANSWER_LENGTH:
            answer = answer[: settings.MAX_ANSWER_LENGTH].rsplit(" ", 1)[0] + "."

        sources = [
            {"document": best_doc.get("id", "kb"), "topic": best_doc.get("topic", "general")}
        ]

        # Related questions from other high-scoring results
        related = [
            r[0].get("title", "")
            for r in results[1:4]
            if r[1] > settings.SIMILARITY_THRESHOLD
        ]

        return self._build_response(answer, float(best_conf), sources, related)

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _detect_course_from_text(text: str) -> Optional[str]:
        """Extract a course name from free text using simple pattern matching."""
        text_lower = text.lower()
        patterns = [
            (r"computer science|cse", "Computer Science"),
            (r"electronics.*(communication)?|ece", "Electronics and Communication Engineering"),
            (r"mechanical|mech\b", "Mechanical Engineering"),
            (r"civil\b", "Civil Engineering"),
            (r"electrical.*electronics|eee", "Electrical and Electronics Engineering"),
        ]
        for pattern, name in patterns:
            if re.search(pattern, text_lower):
                return name
        return None

    @staticmethod
    def _build_response(
        answer: str,
        confidence: float,
        sources: List[Dict],
        related: List[str],
    ) -> Dict:
        return {
            "answer": answer,
            "confidence": round(confidence, 3),
            "sources": sources,
            "related_questions": [r for r in related if r],
        }

    @staticmethod
    def _not_found(topic: str) -> Dict:
        return {
            "answer": (
                f"I'm sorry, I don't have specific information about that right now. "
                "Please contact our admissions office at admissions@abccollege.edu "
                "or call +91-44-XXXX-XXXX for detailed guidance."
            ),
            "confidence": 0.0,
            "sources": [],
            "related_questions": [
                "What courses are available?",
                "What is the fee structure?",
                "How do I apply?",
            ],
        }


# Global singleton
qa_service = QAService()
