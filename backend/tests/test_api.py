"""End-to-end API endpoint tests for careers, students, resources, readiness, and comparison."""


def test_health_and_seeded_careers(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"

    careers_res = client.get("/api/careers")
    assert careers_res.status_code == 200
    careers = careers_res.json()
    assert len(careers) == 7
    slugs = {c["slug"] for c in careers}
    assert {
        "ai-ml-engineer",
        "data-scientist",
        "data-analyst",
        "python-developer",
        "full-stack-developer",
        "backend-developer",
        "software-engineer",
    }.issubset(slugs)

    detail_res = client.get("/api/careers/ai-ml-engineer")
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["title"] == "AI/ML Engineer"
    assert len(detail["requirements"]) >= 8
    assert len(detail["suggested_projects"]) >= 3
    assert len(detail["resources"]) >= 5


def test_student_creation_and_validation(client):
    # Invalid payload should return 422
    bad = client.post(
        "/api/students",
        json={
            "name": "A",
            "degree": "B.Tech",
            "branch": "CSE",
            "academic_year": "3rd Year",
            "target_career_slug": "ai-ml-engineer",
            "daily_hours": 0.1,
            "learning_style": "hands-on",
            "timeline_weeks": 12,
            "skills": [],
        },
    )
    assert bad.status_code == 422

    # Valid payload
    created = client.post(
        "/api/students",
        json={
            "name": "Maya Patel",
            "degree": "B.Tech",
            "branch": "AI & Data Science",
            "academic_year": "2nd Year",
            "target_career_slug": "ai-ml-engineer",
            "daily_hours": 2.0,
            "learning_style": "hands-on",
            "timeline_weeks": 12,
            "skills": [
                {"skill_slug": "python", "proficiency_level": 2},
                {"skill_slug": "git-github", "proficiency_level": 2},
            ],
        },
    )
    assert created.status_code == 201
    data = created.json()
    assert data["name"] == "Maya Patel"
    assert data["target_career_slug"] == "ai-ml-engineer"
    assert len(data["skills"]) == 2

    fetched = client.get(f"/api/students/{data['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["name"] == "Maya Patel"


def test_resources_filtering_and_internship_readiness(client):
    all_res = client.get("/api/resources")
    assert all_res.status_code == 200
    assert len(all_res.json()) >= 30

    py_beg = client.get("/api/resources?skill=python&level=Beginner")
    assert py_beg.status_code == 200
    items = py_beg.json()
    assert len(items) >= 1
    assert all(item["skill_slug"] == "python" and item["level"] == "Beginner" for item in items)
    assert all(item["url"].startswith("https://") for item in all_res.json())

    readiness = client.get("/api/internship-readiness?student_id=1")
    assert readiness.status_code == 200
    r_data = readiness.json()
    assert r_data["total_items"] >= 8
    assert "DSA" in r_data["categories"]

    toggled = client.post(
        "/api/internship-readiness/toggle",
        json={"student_id": 1, "item_key": "resume_ats_onepage", "completed": True},
    )
    assert toggled.status_code == 200
    assert any(i["key"] == "resume_ats_onepage" and i["completed"] for i in toggled.json()["items"])


def test_career_comparison(client):
    res = client.post(
        "/api/career/compare",
        json={
            "career_a_slug": "ai-ml-engineer",
            "career_b_slug": "backend-developer",
            "daily_hours": 2.5,
            "skills": [
                {"skill_slug": "python", "proficiency_level": 3},
                {"skill_slug": "sql", "proficiency_level": 2},
            ],
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["career_a"]["career_slug"] == "ai-ml-engineer"
    assert data["career_b"]["career_slug"] == "backend-developer"
    assert "Estimate only" in data["career_a"]["effort_disclaimer"]
    assert len(data["shared_skills"]) >= 3

    same = client.post(
        "/api/career/compare",
        json={"career_a_slug": "ai-ml-engineer", "career_b_slug": "ai-ml-engineer"},
    )
    assert same.status_code == 422
