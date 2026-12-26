"""
Integration tests for the QA API routes.
Tests run against the FastAPI TestClient (no live HTTP calls needed).
"""

import pytest


class TestHealthEndpoint:
    def test_root(self, client):
        resp = client.get("/")
        assert resp.status_code == 200
        assert resp.json()["success"] is True

    def test_health(self, client):
        resp = client.get("/health")
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert data["data"]["status"] == "healthy"
        assert "documents_loaded" in data["data"]


class TestAuthProtection:
    def test_no_key_rejected(self, client):
        resp = client.post("/api/v1/qa/answer", json={
            "question": "What is the fee?",
            "category": "admission",
        })
        assert resp.status_code == 401

    def test_wrong_key_rejected(self, client):
        resp = client.post(
            "/api/v1/qa/answer",
            json={"question": "What is the fee?", "category": "admission"},
            headers={"Authorization": "Bearer wrong-key"},
        )
        assert resp.status_code == 401


class TestAnswerEndpoint:
    def test_basic_answer(self, client, auth_headers):
        resp = client.post(
            "/api/v1/qa/answer",
            json={"question": "What is the fee for Computer Science?", "category": "admission"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert "answer" in body["data"]
        assert "confidence" in body["data"]

    def test_answer_with_context(self, client, auth_headers):
        resp = client.post(
            "/api/v1/qa/answer",
            json={
                "question": "Am I eligible?",
                "category": "admission",
                "context": {
                    "entrance_rank": 1500,
                    "marks_12th": 83.0,
                    "preferred_course": "Computer Science",
                },
            },
            headers=auth_headers,
        )
        assert resp.status_code == 200
        assert resp.json()["success"] is True

    def test_alumni_question(self, client, auth_headers):
        resp = client.post(
            "/api/v1/qa/answer",
            json={"question": "How do I get my transcript?", "category": "alumni"},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        assert resp.json()["success"] is True

    def test_invalid_category(self, client, auth_headers):
        resp = client.post(
            "/api/v1/qa/answer",
            json={"question": "some question", "category": "other"},
            headers=auth_headers,
        )
        assert resp.status_code == 422  # Pydantic validation error


class TestEligibilityEndpoint:
    def test_eligible_student(self, client, auth_headers):
        resp = client.post(
            "/api/v1/qa/eligibility",
            json={
                "rank": 1200,
                "marks_12th": 87.5,
                "category": "General",
                "preferred_course": "Computer Science",
            },
            headers=auth_headers,
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert body["data"]["eligible"] is True

    def test_not_eligible_student(self, client, auth_headers):
        resp = client.post(
            "/api/v1/qa/eligibility",
            json={
                "rank": 9000,
                "marks_12th": 87.5,
                "category": "General",
                "preferred_course": "Computer Science",
            },
            headers=auth_headers,
        )
        assert resp.status_code == 200
        assert resp.json()["data"]["eligible"] is False

    def test_invalid_marks(self, client, auth_headers):
        resp = client.post(
            "/api/v1/qa/eligibility",
            json={
                "rank": 1000,
                "marks_12th": 150.0,   # invalid
                "category": "General",
                "preferred_course": "CSE",
            },
            headers=auth_headers,
        )
        assert resp.status_code == 422

    def test_invalid_category(self, client, auth_headers):
        resp = client.post(
            "/api/v1/qa/eligibility",
            json={
                "rank": 1000,
                "marks_12th": 80.0,
                "category": "Unknown",
                "preferred_course": "CSE",
            },
            headers=auth_headers,
        )
        assert resp.status_code == 422


class TestCoursesEndpoint:
    def test_list_courses(self, client, auth_headers):
        resp = client.get("/api/v1/qa/courses", headers=auth_headers)
        assert resp.status_code == 200
        body = resp.json()
        assert body["data"]["total"] == 5

    def test_get_specific_course(self, client, auth_headers):
        resp = client.get("/api/v1/qa/courses/CS", headers=auth_headers)
        assert resp.status_code == 200
        body = resp.json()
        assert "Computer Science" in body["data"]["course_name"]

    def test_course_not_found(self, client, auth_headers):
        resp = client.get("/api/v1/qa/courses/UNKNOWN999", headers=auth_headers)
        assert resp.status_code == 404


class TestSearchEndpoint:
    def test_basic_search(self, client, auth_headers):
        resp = client.post(
            "/api/v1/qa/search",
            json={"query": "scholarship", "category": "admission", "limit": 3},
            headers=auth_headers,
        )
        assert resp.status_code == 200
        body = resp.json()
        assert body["success"] is True
        assert isinstance(body["data"]["results"], list)

    def test_alumni_search(self, client, auth_headers):
        resp = client.post(
            "/api/v1/qa/search",
            json={"query": "higher studies mtech", "category": "alumni", "limit": 5},
            headers=auth_headers,
        )
        assert resp.status_code == 200


class TestScholarshipsEndpoint:
    def test_list_all_scholarships(self, client, auth_headers):
        resp = client.get("/api/v1/qa/scholarships", headers=auth_headers)
        assert resp.status_code == 200
        body = resp.json()
        assert body["data"]["total"] >= 5

    def test_filter_by_type(self, client, auth_headers):
        resp = client.get(
            "/api/v1/qa/scholarships?type=merit", headers=auth_headers
        )
        assert resp.status_code == 200
        scholarships = resp.json()["data"]["scholarships"]
        for s in scholarships:
            assert s["type"] == "merit"


class TestFAQEndpoint:
    def test_admission_faq(self, client, auth_headers):
        resp = client.get("/api/v1/qa/faq?category=admission", headers=auth_headers)
        assert resp.status_code == 200
        assert resp.json()["data"]["total"] >= 3

    def test_alumni_faq(self, client, auth_headers):
        resp = client.get("/api/v1/qa/faq?category=alumni", headers=auth_headers)
        assert resp.status_code == 200

    def test_invalid_faq_category(self, client, auth_headers):
        resp = client.get("/api/v1/qa/faq?category=other", headers=auth_headers)
        assert resp.status_code == 400


class TestCollegeInfoEndpoint:
    def test_college_info(self, client, auth_headers):
        resp = client.get("/api/v1/qa/college-info", headers=auth_headers)
        assert resp.status_code == 200
        body = resp.json()
        assert "college" in body["data"]
        assert "placements" in body["data"]


class TestAlumniInfoEndpoint:
    def test_alumni_info(self, client, auth_headers):
        resp = client.get("/api/v1/qa/alumni-info", headers=auth_headers)
        assert resp.status_code == 200
        body = resp.json()
        assert "association" in body["data"]
        assert "benefits" in body["data"]
