"""
Unit tests for the NLP service (intent classification, entity extraction,
sentiment analysis, question detection).

These tests do NOT require Whisper or a network connection — they only
exercise the pure-Python NLP logic.
"""

import pytest
from app.services.nlp_service import (
    analyze_sentiment,
    classify_intent,
    extract_entities,
    process_text,
    _is_question,
)


# ---------------------------------------------------------------------------
# Intent classification tests
# ---------------------------------------------------------------------------

class TestClassifyIntent:

    def test_provide_rank(self, admission_rank_text):
        intent, conf = classify_intent(admission_rank_text, "admission")
        assert intent == "provide_rank"
        assert conf >= 0.8

    def test_provide_marks(self, admission_marks_text):
        intent, conf = classify_intent(admission_marks_text, "admission")
        assert intent == "provide_marks"
        assert conf >= 0.8

    def test_provide_name(self, admission_name_text):
        intent, conf = classify_intent(admission_name_text, "admission")
        assert intent == "provide_name"
        assert conf >= 0.8

    def test_provide_course(self, admission_course_text):
        intent, conf = classify_intent(admission_course_text, "admission")
        assert intent == "provide_course"
        assert conf >= 0.8

    def test_ask_fee(self, question_text):
        intent, conf = classify_intent(question_text, "admission")
        assert intent == "ask_fee"
        assert conf >= 0.7

    def test_provide_yes(self, yes_text):
        intent, conf = classify_intent(yes_text, "admission")
        assert intent == "provide_yes"

    def test_provide_no(self, no_text):
        intent, conf = classify_intent(no_text, "alumni")
        assert intent == "provide_no"

    def test_employment_employed(self, alumni_employed_text):
        intent, conf = classify_intent(alumni_employed_text, "alumni")
        assert intent == "provide_employment_status"

    def test_higher_studies(self, alumni_higher_studies_text):
        intent, conf = classify_intent(alumni_higher_studies_text, "alumni")
        assert intent == "provide_higher_studies"

    def test_unclear_returns_low_confidence(self):
        intent, conf = classify_intent("hmm", "admission")
        assert intent == "unclear"
        assert conf <= 0.5

    def test_scholarship_question(self):
        intent, _ = classify_intent("Are there any scholarships available?", "admission")
        assert intent == "ask_scholarship"

    def test_placement_question(self):
        intent, _ = classify_intent("What is the placement package?", "admission")
        assert intent == "ask_placement"


# ---------------------------------------------------------------------------
# Entity extraction tests
# ---------------------------------------------------------------------------

class TestExtractEntities:

    def test_rank_extraction(self, admission_rank_text):
        entities = extract_entities(admission_rank_text, context="admission", intent="provide_rank")
        assert "entrance_rank" in entities
        assert entities["entrance_rank"] == 2500

    def test_marks_extraction(self, admission_marks_text):
        entities = extract_entities(admission_marks_text, context="admission", intent="provide_marks")
        assert "marks" in entities
        assert entities["marks"] == 85.5

    def test_course_extraction(self, admission_course_text):
        entities = extract_entities(admission_course_text, context="admission", intent="provide_course")
        assert "course" in entities
        assert "Computer Science" in entities["course"]

    def test_employment_employed(self, alumni_employed_text):
        entities = extract_entities(alumni_employed_text, context="alumni", intent="provide_employment_status")
        assert "employment_status" in entities
        assert entities["employment_status"] == "employed"

    def test_employment_unemployed(self, alumni_unemployed_text):
        entities = extract_entities(alumni_unemployed_text, context="alumni", intent="provide_employment_status")
        assert "employment_status" in entities
        assert entities["employment_status"] == "unemployed"

    def test_higher_studies_true(self, alumni_higher_studies_text):
        entities = extract_entities(alumni_higher_studies_text, context="alumni", intent="provide_higher_studies")
        assert "higher_studies" in entities
        assert entities["higher_studies"] is True

    def test_yes_as_employment_employed(self):
        entities = extract_entities("Yes", context="alumni", intent="provide_yes")
        assert entities.get("employment_status") == "employed"

    def test_no_as_higher_studies_false(self):
        entities = extract_entities("No", context="alumni", intent="provide_no")
        assert entities.get("higher_studies") is False

    def test_rank_bare_number(self):
        entities = extract_entities("3200", context="admission", intent="provide_rank")
        assert entities.get("entrance_rank") == 3200

    def test_marks_scored_pattern(self):
        entities = extract_entities("I got 92 marks", context="admission", intent="provide_marks")
        assert entities.get("marks") == 92.0

    def test_course_mechanical(self):
        entities = extract_entities(
            "I want to do Mechanical Engineering", context="admission", intent="provide_course"
        )
        assert "course" in entities
        assert "Mechanical" in entities["course"]

    def test_multiple_entities_in_one_utterance(self):
        text = "My name is Priya and my rank is 1500"
        entities = extract_entities(text, context="admission", intent="provide_rank")
        assert "entrance_rank" in entities
        assert entities["entrance_rank"] == 1500


# ---------------------------------------------------------------------------
# Question detection tests
# ---------------------------------------------------------------------------

class TestIsQuestion:

    def test_explicit_question_mark(self):
        assert _is_question("What is the fee?") is True

    def test_starts_with_what(self):
        assert _is_question("What courses do you offer") is True

    def test_starts_with_how(self):
        assert _is_question("How much does it cost") is True

    def test_statement_not_question(self):
        assert _is_question("My rank is 2500") is False

    def test_yes_not_question(self):
        assert _is_question("Yes") is False

    def test_no_not_question(self):
        assert _is_question("No") is False


# ---------------------------------------------------------------------------
# Sentiment tests
# ---------------------------------------------------------------------------

class TestSentiment:

    def test_positive(self):
        assert analyze_sentiment("Yes, that sounds great") == "positive"

    def test_negative(self):
        assert analyze_sentiment("No, I don't have a job") == "negative"

    def test_neutral(self):
        assert analyze_sentiment("My rank is 2500") == "neutral"


# ---------------------------------------------------------------------------
# Full pipeline (process_text)
# ---------------------------------------------------------------------------

class TestProcessText:

    def test_full_pipeline_rank(self, admission_rank_text):
        result = process_text(admission_rank_text, context="admission")
        assert result["intent"] == "provide_rank"
        assert result["entities"].get("entrance_rank") == 2500
        assert result["is_question"] is False

    def test_full_pipeline_question(self, question_text):
        result = process_text(question_text, context="admission")
        assert result["is_question"] is True
        assert result["intent"] in {
            "ask_fee", "ask_general", "ask_scholarship", "ask_placement"
        }

    def test_empty_text_returns_unclear(self):
        result = process_text("", context="admission")
        assert result["intent"] == "unclear"
        assert result["confidence"] == 0.0

    def test_expected_intent_hint_used_for_unclear(self):
        result = process_text(
            "hmm not sure", context="admission", expected_intent="provide_rank"
        )
        # When NLP returns "unclear", the hint should be applied
        assert result["intent"] == "provide_rank"

    def test_alumni_employment(self, alumni_employed_text):
        result = process_text(alumni_employed_text, context="alumni")
        assert result["entities"].get("employment_status") == "employed"
        assert result["is_question"] is False
