"""Security & production-readiness regression tests for PathPilot AI."""

from app.database.seed import seed_database
from app.main import app, reset_rate_limiter
from app.models.models import Career, Skill, Student
from fastapi.testclient import TestClient


def test_student_list_excludes_non_sample_profiles(client):
    # Create a real (non-sample) student profile
    created = client.post(
        "/api/students",
        json={
            "name": "Private Student User",
            "degree": "B.Tech",
            "branch": "IT",
            "academic_year": "3rd Year",
            "target_career_slug": "python-developer",
            "daily_hours": 2.0,
            "learning_style": "hands-on",
            "timeline_weeks": 10,
            "skills": [{"skill_slug": "python", "proficiency_level": 2}],
        },
    )
    assert created.status_code == 201
    created_id = created.json()["id"]

    # GET /api/students must only expose sample demo students, never other students
    listing = client.get("/api/students")
    assert listing.status_code == 200
    rows = listing.json()
    assert len(rows) == 1
    assert rows[0]["is_sample"] is True
    assert all(r["id"] != created_id for r in rows)

    # Direct access by known id (for returning localStorage session) still works
    direct = client.get(f"/api/students/{created_id}")
    assert direct.status_code == 200
    assert direct.json()["name"] == "Private Student User"


def test_malformed_pdf_and_filename_sanitization(client):
    # Corrupted %PDF header must return 422, not 500
    corrupted = client.post(
        "/api/resume/analyze",
        files={"file": ("../../evil\x00.pdf", b"%PDF-1.4\nnot-valid-xref", "application/pdf")},
        data={"target_career_slug": "ai-ml-engineer"},
    )
    assert corrupted.status_code == 422
    assert "Could not parse this PDF" in corrupted.json()["detail"]

    # Path traversal filename on valid PDF is stripped to basename
    sample_pdf = client.get("/api/resume/sample-pdf").content
    res = client.post(
        "/api/resume/analyze",
        files={"file": ("../../resume_copy.pdf", sample_pdf, "application/pdf")},
        data={"target_career_slug": "ai-ml-engineer"},
    )
    assert res.status_code == 200
    assert res.json()["filename"] == "resume_copy.pdf"


def test_sqli_like_escaping_and_security_headers(client):
    # SQLi / wildcard probe on resources search
    r_pct = client.get("/api/resources?search=%25")
    assert r_pct.status_code == 200
    assert r_pct.json() == []

    r_sqli = client.get("/api/resources?search=' OR '1'='1")
    assert r_sqli.status_code == 200
    assert r_sqli.json() == []

    # Oversized search query rejected by FastAPI validation
    r_long = client.get("/api/resources?search=" + ("a" * 120))
    assert r_long.status_code == 422

    # SQLi probe on career identifier returns clean 404
    c_sqli = client.get("/api/careers/' OR 1=1 --")
    assert c_sqli.status_code == 404

    # Security headers present on /api/health
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.headers.get("x-content-type-options") == "nosniff"
    assert health.headers.get("x-frame-options") == "DENY"
    assert health.headers.get("referrer-policy") == "strict-origin-when-cross-origin"


def test_seed_idempotency(tmp_path):
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    from app.database.session import Base

    db_file = tmp_path / "idem.db"
    engine = create_engine(f"sqlite:///{db_file}", connect_args={"check_same_thread": False})
    Base.metadata.create_all(bind=engine)
    Session = sessionmaker(bind=engine)
    with Session() as db:
        seed_database(db)
        first_counts = (
            db.query(Skill).count(),
            db.query(Career).count(),
            db.query(Student).count(),
        )
        seed_database(db)
        second_counts = (
            db.query(Skill).count(),
            db.query(Career).count(),
            db.query(Student).count(),
        )
        assert first_counts == second_counts
    engine.dispose()


def test_rate_limiter_enforces_429_for_non_testclient_ip(client):
    reset_rate_limiter()
    # TestClient accepts custom client=(host, port) in Starlette
    limited_client = TestClient(app, client=("203.0.113.10", 50000))
    try:
        statuses = []
        for _ in range(42):
            resp = limited_client.post(
                "/api/analyze-skills",
                json={"target_career_slug": "data-analyst", "skills": []},
            )
            statuses.append(resp.status_code)
        assert 429 in statuses
        assert resp.headers.get("retry-after") == "60"

        # Ensure CORS headers are still preserved on 429 rate-limit responses
        cors_429 = limited_client.post(
            "/api/analyze-skills",
            headers={"Origin": "http://localhost:5173"},
            json={"target_career_slug": "data-analyst", "skills": []},
        )
        assert cors_429.status_code == 429
        assert cors_429.headers.get("access-control-allow-origin") == "http://localhost:5173"
    finally:
        reset_rate_limiter()
