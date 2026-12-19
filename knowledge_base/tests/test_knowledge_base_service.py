"""
Unit tests for KnowledgeBaseService
"""

import pytest
from app.services.knowledge_base_service import knowledge_base_service


class TestCourseRetrieval:
    def test_all_courses_loaded(self):
        courses = knowledge_base_service.get_all_courses()
        assert len(courses) == 5

    def test_get_course_by_name(self):
        course = knowledge_base_service.get_course("Computer Science")
        assert course is not None
        assert course["code"] == "CS"

    def test_get_course_by_code(self):
        course = knowledge_base_service.get_course("ECE")
        assert course is not None
        assert "Electronics" in course["name"]

    def test_get_course_case_insensitive(self):
        course = knowledge_base_service.get_course("computer science")
        assert course is not None

    def test_get_course_partial_match(self):
        course = knowledge_base_service.get_course("mechanical")
        assert course is not None
        assert "Mechanical" in course["name"]

    def test_get_course_not_found(self):
        course = knowledge_base_service.get_course("Underwater Basket Weaving")
        assert course is None

    def test_course_has_required_fields(self):
        course = knowledge_base_service.get_course("CS")
        required = ["name", "full_name", "duration", "total_seats", "fee_per_year", "eligibility"]
        for field in required:
            assert field in course, f"Missing field: {field}"


class TestFeeRetrieval:
    def test_get_cs_fee(self):
        fee = knowledge_base_service.get_course_fee("Computer Science")
        assert fee is not None
        assert fee["annual_fee"] == 450000
        assert fee["total_4_year"] == 1800000

    def test_fee_has_breakdown(self):
        fee = knowledge_base_service.get_course_fee("Computer Science")
        assert "fee_breakdown" in fee
        breakdown = fee["fee_breakdown"]
        assert "tuition_fee" in breakdown

    def test_fee_unknown_course(self):
        fee = knowledge_base_service.get_course_fee("Unknown Course")
        assert fee is None


class TestEligibilityCheck:
    def test_eligible_general_cs(self):
        result = knowledge_base_service.check_eligibility(
            rank=1500, marks_12th=85.0, student_category="General",
            preferred_course="Computer Science"
        )
        assert result["eligible"] is True
        assert result["eligibility_status"] == "qualified"
        assert result["cutoff_rank"] == 3000

    def test_not_eligible_rank_too_high(self):
        result = knowledge_base_service.check_eligibility(
            rank=5000, marks_12th=85.0, student_category="General",
            preferred_course="Computer Science"
        )
        assert result["eligible"] is False
        assert "rank" in result["eligibility_status"]

    def test_not_eligible_low_marks(self):
        result = knowledge_base_service.check_eligibility(
            rank=1000, marks_12th=50.0, student_category="General",
            preferred_course="Computer Science"
        )
        assert result["eligible"] is False
        assert "marks" in result["eligibility_status"]

    def test_obc_higher_cutoff(self):
        # Rank 3500 — above General cutoff (3000) but within OBC cutoff (4500)
        result = knowledge_base_service.check_eligibility(
            rank=3500, marks_12th=75.0, student_category="OBC",
            preferred_course="Computer Science"
        )
        assert result["eligible"] is True

    def test_sc_category_cutoff(self):
        result = knowledge_base_service.check_eligibility(
            rank=6500, marks_12th=65.0, student_category="SC",
            preferred_course="Computer Science"
        )
        assert result["eligible"] is True

    def test_unknown_course_returns_not_eligible(self):
        result = knowledge_base_service.check_eligibility(
            rank=1000, marks_12th=85.0, student_category="General",
            preferred_course="Astrology"
        )
        assert result["eligible"] is False
        assert result["eligibility_status"] == "course_not_found"

    def test_scholarship_suggested_for_top_rank(self):
        result = knowledge_base_service.check_eligibility(
            rank=400, marks_12th=92.0, student_category="General",
            preferred_course="Computer Science"
        )
        assert result["eligible"] is True
        names = [s["name"] for s in result["scholarship_eligible"]]
        assert "Gold Merit Scholarship" in names

    def test_next_steps_provided(self):
        result = knowledge_base_service.check_eligibility(
            rank=1000, marks_12th=80.0, student_category="General",
            preferred_course="ECE"
        )
        assert len(result["next_steps"]) > 0


class TestScholarships:
    def test_scholarships_loaded(self):
        scholarships = knowledge_base_service.get_all_scholarships()
        assert len(scholarships) >= 5

    def test_gold_scholarship_exists(self):
        scholarships = knowledge_base_service.get_all_scholarships()
        names = [s["name"] for s in scholarships]
        assert "Gold Merit Scholarship" in names

    def test_sc_st_scholarship_exists(self):
        scholarships = knowledge_base_service.get_all_scholarships()
        types = [s["type"] for s in scholarships]
        assert "government" in types

    def test_scholarship_for_top_rank(self):
        scholarships = knowledge_base_service.get_scholarships_for_rank(rank=300, marks_12th=91.0)
        assert len(scholarships) >= 1
        # Should get Gold at minimum
        names = [s["name"] for s in scholarships]
        assert any("Gold" in n for n in names)

    def test_no_merit_scholarship_for_poor_rank(self):
        scholarships = knowledge_base_service.get_scholarships_for_rank(rank=5000, marks_12th=70.0)
        merit = [s for s in scholarships if s.get("type") == "merit"] if scholarships else []
        # Should have zero merit scholarships
        assert len(merit) == 0


class TestAlumniInfo:
    def test_alumni_info_loaded(self):
        info = knowledge_base_service.get_alumni_info()
        assert info != {}

    def test_alumni_benefits_non_empty(self):
        benefits = knowledge_base_service.get_alumni_benefits()
        assert len(benefits) >= 3

    def test_higher_studies_info(self):
        hs = knowledge_base_service.get_higher_studies_info()
        assert "mtech_programs" in hs

    def test_alumni_faq(self):
        faqs = knowledge_base_service.get_faq("alumni")
        assert len(faqs) >= 3
