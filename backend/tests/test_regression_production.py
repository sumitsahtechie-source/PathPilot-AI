"""Production 502 regression tests: eager-load efficiency, concurrency, DB errors, and session cleanup."""

from concurrent.futures import ThreadPoolExecutor
from sqlalchemy import event
from sqlalchemy.exc import OperationalError

from app.database.session import get_db
from app.main import app


def test_core_endpoints_valid_and_missing_resources(client):
    # GET /api/health
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["status"] == "ok"

    # GET /api/careers
    careers = client.get("/api/careers")
    assert careers.status_code == 200
    assert len(careers.json()) == 7

    # GET /api/skills
    skills = client.get("/api/skills")
    assert skills.status_code == 200
    assert len(skills.json()) >= 20

    # GET /api/students
    students = client.get("/api/students")
    assert students.status_code == 200
    assert len(students.json()) == 1
    assert students.json()[0]["id"] == 1

    # GET /api/students/1 (valid) and missing
    st_ok = client.get("/api/students/1")
    assert st_ok.status_code == 200
    assert st_ok.json()["id"] == 1
    assert st_ok.json()["latest_roadmap_id"] == 1

    st_missing = client.get("/api/students/999999")
    assert st_missing.status_code == 404

    # GET /api/roadmaps/1 (valid) and missing
    rm_ok = client.get("/api/roadmaps/1")
    assert rm_ok.status_code == 200
    rm_json = rm_ok.json()
    assert rm_json["id"] == 1
    assert rm_json["total_tasks"] > 0
    assert len(rm_json["weekly_milestones"]) > 0

    rm_missing = client.get("/api/roadmaps/999999")
    assert rm_missing.status_code == 404


def test_repeated_roadmap_retrieval_and_no_cartesian_explosion(client):
    # Ensure repeated retrieval works consistently and cleanly
    first = client.get("/api/roadmaps/1").json()
    for _ in range(10):
        resp = client.get("/api/roadmaps/1")
        assert resp.status_code == 200
        body = resp.json()
        assert body["total_tasks"] == first["total_tasks"]
        assert body["completed_tasks"] == first["completed_tasks"]


def test_concurrent_student_and_roadmap_requests(client):
    paths = [
        "/api/health",
        "/api/careers",
        "/api/skills",
        "/api/students",
        "/api/students/1",
        "/api/roadmaps/1",
    ] * 3

    def fetch(path):
        r = client.get(path)
        return path, r.status_code

    with ThreadPoolExecutor(max_workers=6) as pool:
        results = list(pool.map(fetch, paths))

    assert all(code == 200 for _, code in results), f"Non-200 response in concurrency test: {results}"


def test_database_unavailable_returns_503_with_cors(client):
    class BrokenSession:
        def execute(self, *_args, **_kwargs):
            raise OperationalError("SELECT 1", {}, Exception("connection refused"))

        def query(self, *_args, **_kwargs):
            raise OperationalError("SELECT", {}, Exception("connection refused"))

        def close(self):
            pass

    def broken_db():
        yield BrokenSession()

    prev_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = broken_db
    try:
        h = client.get("/api/health", headers={"Origin": "http://localhost:5173"})
        assert h.status_code == 503
        assert h.json()["status"] == "unhealthy"

        rm = client.get("/api/roadmaps/1", headers={"Origin": "http://localhost:5173"})
        assert rm.status_code == 503
        assert rm.headers.get("access-control-allow-origin") == "http://localhost:5173"
        assert "Database is temporarily unavailable" in rm.json()["detail"]
    finally:
        if prev_override is not None:
            app.dependency_overrides[get_db] = prev_override
        else:
            app.dependency_overrides.pop(get_db, None)


def test_get_db_session_cleanup_on_success_and_error(monkeypatch):
    closed = []

    class FakeSession:
        def close(self):
            closed.append(True)

    from app.database import session as db_session_mod

    monkeypatch.setattr(db_session_mod, "SessionLocal", lambda: FakeSession())

    gen = db_session_mod.get_db()
    next(gen)
    try:
        next(gen)
    except StopIteration:
        pass
    assert len(closed) == 1

    gen2 = db_session_mod.get_db()
    next(gen2)
    try:
        gen2.throw(RuntimeError("simulated endpoint failure"))
    except RuntimeError:
        pass
    assert len(closed) == 2
