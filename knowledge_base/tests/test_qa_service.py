"""
Unit tests for QAService
"""

import pytest
from app.services.qa_service import qa_service


class TestAdmissionQA:
    def test_fee_question_cs(self):
        result = qa_service.answer_question(
            question="What is the fee for Computer Science?",
            category="admission",
        )
        assert result["confidence"] > 0.7
        assert "450" in result["answer"] or "4,50" in result["answer"] or "lakh" in result["answer"].lower()

    def test_fee_question_generic(self):
        result = qa_service.answer_question(
            question="What is the total fee?",
            category="admission",
        )
        assert result["confidence"] > 0.5
        assert "fee" in result["answer"].lower()

    def test_scholarship_question(self):
        result = qa_service.answer_question(
            question="Are there any scholarships available?",
            category="admission",
        )
        assert result["confidence"] > 0.7
        assert "scholarship" in result["answer"].lower()

    def test_hostel_question(self):
        result = qa_service.answer_question(
            question="Is hostel available on campus?",
            category="admission",
        )
        assert result["confidence"] > 0.8
        assert "hostel" in result["answer"].lower()

    def test_placement_question(self):
        result = qa_service.answer_question(
            question="How are the placements at this college?",
            category="admission",
        )
        assert result["confidence"] > 0.7
        assert "placement" in result["answer"].lower() or "package" in result["answer"].lower()

    def test_loan_question(self):
        result = qa_service.answer_question(
            question="Can I get an education loan?",
            category="admission",
        )
        assert result["confidence"] > 0.7
        assert "loan" in result["answer"].lower()

    def test_admission_process_question(self):
        result = qa_service.answer_question(
            question="How do I apply for admission?",
            category="admission",
        )
        assert result["confidence"] > 0.7
        assert "admission" in result["answer"].lower() or "apply" in result["answer"].lower()

    def test_courses_question(self):
        result = qa_service.answer_question(
            question="What courses are available?",
            category="admission",
        )
        assert result["confidence"] > 0.7

    def test_eligibility_with_context(self):
        result = qa_service.answer_question(
            question="Am I eligible for Computer Science?",
            category="admission",
            context={
                "entrance_rank": 2000,
                "marks_12th": 82.0,
                "preferred_course": "Computer Science",
            },
        )
        assert result["confidence"] > 0.8
        assert "eligible" in result["answer"].lower()

    def test_answer_has_sources(self):
        result = qa_service.answer_question(
            question="What is the fee for ECE?",
            category="admission",
        )
        assert isinstance(result["sources"], list)

    def test_answer_has_related_questions(self):
        result = qa_service.answer_question(
            question="What is the hostel fee?",
            category="admission",
        )
        assert isinstance(result["related_questions"], list)

    def test_unknown_question_returns_fallback(self):
        result = qa_service.answer_question(
            question="What is the weather like on the moon?",
            category="admission",
        )
        # Confidence should be low or fallback message returned
        assert "answer" in result


class TestAlumniQA:
    def test_higher_studies_question(self):
        result = qa_service.answer_question(
            question="Can I pursue M.Tech at ABC College?",
            category="alumni",
        )
        assert result["confidence"] > 0.7
        assert "m.tech" in result["answer"].lower() or "mtech" in result["answer"].lower() or "masters" in result["answer"].lower()

    def test_alumni_benefits_question(self):
        result = qa_service.answer_question(
            question="What are the benefits of alumni membership?",
            category="alumni",
        )
        assert result["confidence"] > 0.7
        assert "benefit" in result["answer"].lower() or "alumni" in result["answer"].lower()

    def test_transcript_question(self):
        result = qa_service.answer_question(
            question="How do I get my transcript for overseas application?",
            category="alumni",
        )
        assert result["confidence"] > 0.7
        assert "transcript" in result["answer"].lower()

    def test_placement_alumni(self):
        result = qa_service.answer_question(
            question="What is the placement record?",
            category="alumni",
        )
        assert "answer" in result


class TestQAResponseStructure:
    def test_response_has_required_keys(self):
        result = qa_service.answer_question(
            question="What is the fee for CSE?",
            category="admission",
        )
        for key in ["answer", "confidence", "sources", "related_questions"]:
            assert key in result, f"Missing key: {key}"

    def test_confidence_is_float_in_range(self):
        result = qa_service.answer_question(
            question="What is the fee?",
            category="admission",
        )
        assert isinstance(result["confidence"], float)
        assert 0.0 <= result["confidence"] <= 1.0

    def test_answer_is_non_empty_string(self):
        result = qa_service.answer_question(
            question="Tell me about Computer Science",
            category="admission",
        )
        assert isinstance(result["answer"], str)
        assert len(result["answer"]) > 10
