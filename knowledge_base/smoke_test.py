"""
Smoke test — hits every endpoint and prints results.
Run with: python smoke_test.py
"""
import urllib.request
import json
import sys

BASE = "http://localhost:8002"
KEY  = "member3-api-key"
PASS = 0
FAIL = 0


def get(path):
    req = urllib.request.Request(
        BASE + path,
        headers={"Authorization": "Bearer " + KEY}
    )
    return json.loads(urllib.request.urlopen(req, timeout=10).read())


def post(path, body):
    data = json.dumps(body).encode()
    req = urllib.request.Request(
        BASE + path, data=data,
        headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"}
    )
    return json.loads(urllib.request.urlopen(req, timeout=10).read())


def check(label, condition, detail=""):
    global PASS, FAIL
    if condition:
        print(f"  PASS  {label}")
        PASS += 1
    else:
        print(f"  FAIL  {label}  <-- {detail}")
        FAIL += 1


print("=" * 60)
print("  Knowledge Base Service — Smoke Test")
print("=" * 60)

# ── Root ──────────────────────────────────────────────────────
print("\n[ GET / ]")
r = get("/")
check("success=True", r["success"] is True)
check("message present", bool(r.get("message")))

# ── Health ────────────────────────────────────────────────────
print("\n[ GET /health ]")
r = get("/health")
check("status=healthy", r["data"]["status"] == "healthy")
check("admission docs loaded", r["data"]["documents_loaded"]["admission"] > 0,
      r["data"]["documents_loaded"])
check("alumni docs loaded",    r["data"]["documents_loaded"]["alumni"] > 0)

# ── Courses list ──────────────────────────────────────────────
print("\n[ GET /api/v1/qa/courses ]")
r = get("/api/v1/qa/courses")
check("5 courses returned", r["data"]["total"] == 5, r["data"]["total"])
codes = [c["code"] for c in r["data"]["courses"]]
check("CSE present",  "CS"  in codes)
check("ECE present",  "ECE" in codes)

# ── Single course ─────────────────────────────────────────────
print("\n[ GET /api/v1/qa/courses/CS ]")
r = get("/api/v1/qa/courses/CS")
check("course_name has Computer Science", "Computer Science" in r["data"]["course_name"])
check("fee_per_year=450000", r["data"]["fee_per_year"] == 450000, r["data"]["fee_per_year"])
check("seats=120",           r["data"]["total_seats"] == 120)

# ── Eligibility — eligible ────────────────────────────────────
print("\n[ POST /api/v1/qa/eligibility  (eligible) ]")
r = post("/api/v1/qa/eligibility", {
    "rank": 1500, "marks_12th": 85.0,
    "category": "General", "preferred_course": "Computer Science"
})
check("eligible=True",  r["data"]["eligible"] is True)
check("status=qualified", r["data"]["eligibility_status"] == "qualified")
check("scholarship suggested", len(r["data"]["scholarship_eligible"]) > 0)
print("    scholarships:", [s["name"] for s in r["data"]["scholarship_eligible"]])

# ── Eligibility — not eligible ────────────────────────────────
print("\n[ POST /api/v1/qa/eligibility  (not eligible - rank too high) ]")
r = post("/api/v1/qa/eligibility", {
    "rank": 9000, "marks_12th": 85.0,
    "category": "General", "preferred_course": "Computer Science"
})
check("eligible=False", r["data"]["eligible"] is False)
check("message present", len(r["data"]["message"]) > 10)

# ── QA: fee question ──────────────────────────────────────────
print("\n[ POST /api/v1/qa/answer  (fee) ]")
r = post("/api/v1/qa/answer", {
    "question": "What is the fee for Computer Science?",
    "category": "admission"
})
ans = r["data"]["answer"]
check("confidence > 0.7", r["data"]["confidence"] > 0.7, r["data"]["confidence"])
check("answer mentions lakh or fee", "lakh" in ans.lower() or "fee" in ans.lower())
check("related_questions present", len(r["data"]["related_questions"]) > 0)
print("    answer:", ans[:120], "...")

# ── QA: scholarship question ──────────────────────────────────
print("\n[ POST /api/v1/qa/answer  (scholarship) ]")
r = post("/api/v1/qa/answer", {
    "question": "Are there any scholarships available?",
    "category": "admission"
})
check("confidence > 0.7", r["data"]["confidence"] > 0.7, r["data"]["confidence"])
check("answer mentions scholarship", "scholarship" in r["data"]["answer"].lower())
print("    answer:", r["data"]["answer"][:120], "...")

# ── QA: hostel question ───────────────────────────────────────
print("\n[ POST /api/v1/qa/answer  (hostel) ]")
r = post("/api/v1/qa/answer", {
    "question": "Is hostel accommodation available?",
    "category": "admission"
})
check("confidence > 0.8", r["data"]["confidence"] > 0.8, r["data"]["confidence"])
check("answer mentions hostel", "hostel" in r["data"]["answer"].lower())
print("    answer:", r["data"]["answer"][:120], "...")

# ── QA: eligibility with context ─────────────────────────────
print("\n[ POST /api/v1/qa/answer  (eligibility with context) ]")
r = post("/api/v1/qa/answer", {
    "question": "Am I eligible for Computer Science?",
    "category": "admission",
    "context": {"entrance_rank": 2000, "marks_12th": 82.0, "preferred_course": "Computer Science"}
})
check("confidence > 0.8", r["data"]["confidence"] > 0.8, r["data"]["confidence"])
check("answer mentions eligible", "eligible" in r["data"]["answer"].lower())
print("    answer:", r["data"]["answer"][:120], "...")

# ── QA: alumni M.Tech ─────────────────────────────────────────
print("\n[ POST /api/v1/qa/answer  (alumni higher studies) ]")
r = post("/api/v1/qa/answer", {
    "question": "Can I pursue M.Tech at ABC College?",
    "category": "alumni"
})
check("confidence > 0.7", r["data"]["confidence"] > 0.7, r["data"]["confidence"])
print("    answer:", r["data"]["answer"][:120], "...")

# ── Scholarships list ─────────────────────────────────────────
print("\n[ GET /api/v1/qa/scholarships ]")
r = get("/api/v1/qa/scholarships")
check("at least 5 scholarships", r["data"]["total"] >= 5, r["data"]["total"])
for s in r["data"]["scholarships"]:
    print("   ", s["name"], "-", s["benefit"])

# ── Scholarships filter ───────────────────────────────────────
print("\n[ GET /api/v1/qa/scholarships?type=merit ]")
r = get("/api/v1/qa/scholarships?type=merit")
check("only merit type returned", all(s["type"] == "merit" for s in r["data"]["scholarships"]))
check("at least 3 merit scholarships", r["data"]["total"] >= 3, r["data"]["total"])

# ── Search ────────────────────────────────────────────────────
print("\n[ POST /api/v1/qa/search ]")
r = post("/api/v1/qa/search", {
    "query": "scholarship merit fee waiver",
    "category": "admission",
    "limit": 5
})
check("at least 1 result", r["data"]["total"] >= 1, r["data"]["total"])
for res in r["data"]["results"]:
    print("   ", res["title"], "| relevance:", res["relevance"])

# ── FAQ ───────────────────────────────────────────────────────
print("\n[ GET /api/v1/qa/faq?category=admission ]")
r = get("/api/v1/qa/faq?category=admission")
check("at least 3 FAQs", r["data"]["total"] >= 3, r["data"]["total"])

print("\n[ GET /api/v1/qa/faq?category=alumni ]")
r = get("/api/v1/qa/faq?category=alumni")
check("at least 3 alumni FAQs", r["data"]["total"] >= 3, r["data"]["total"])

# ── College info ──────────────────────────────────────────────
print("\n[ GET /api/v1/qa/college-info ]")
r = get("/api/v1/qa/college-info")
check("college key present",  "college" in r["data"])
check("placements key present", "placements" in r["data"])
print("    college:", r["data"]["college"].get("name"))

# ── Alumni info ───────────────────────────────────────────────
print("\n[ GET /api/v1/qa/alumni-info ]")
r = get("/api/v1/qa/alumni-info")
check("association key present", "association" in r["data"])
check("benefits present",        len(r["data"]["benefits"]) > 0)
print("    association:", r["data"]["association"].get("name"))

# ── Auth protection ───────────────────────────────────────────
print("\n[ Auth: no key should return 401 ]")
try:
    req = urllib.request.Request(BASE + "/api/v1/qa/courses")
    urllib.request.urlopen(req, timeout=5)
    check("401 on missing key", False, "got 200 instead")
except urllib.error.HTTPError as e:
    check("401 on missing key", e.code == 401, e.code)

# ── Summary ───────────────────────────────────────────────────
print()
print("=" * 60)
print(f"  PASSED: {PASS}  |  FAILED: {FAIL}")
print("=" * 60)

sys.exit(0 if FAIL == 0 else 1)
