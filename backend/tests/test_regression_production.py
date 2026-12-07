"""Production 502 regression tests: eager-load efficiency, concurrency, DB errors, and session cleanup."""

from concurrent.futures import ThreadPoolExecutor
import logging
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from app.database.seed import seed_database
from app.database.session import Base, get_db
from app.main import app
from app.models.models import Roadmap, Student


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


def test_seed_database_batched_and_warm_restart_idempotent(tmp_path):
    db_file = tmp_path / "seed_test.db"
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
    Base.metadata.create_all(bind=engine)

    exec_batches = []
    statements = []

    def count_exec(_conn, clauseelement, _multiparams, _params, _execution_options):
        exec_batches.append(str(clauseelement))

    def count_sql(_conn, _cursor, statement, _parameters, _context, _executemany):
        statements.append(statement)

    event.listen(engine, "before_execute", count_exec)
    event.listen(engine, "before_cursor_execute", count_sql)
    try:
        db = TestingSessionLocal()
        try:
            seed_database(db)
            initial_batch_count = len(exec_batches)
            assert db.query(Student).count() == 1
            assert db.query(Roadmap).count() == 1
            # Batching tasks + progress + resources + requirements keeps ORM execute batches bounded
            assert initial_batch_count <= 100, f"Unexpectedly high initial seed execute batches: {initial_batch_count}"

            statements.clear()
            exec_batches.clear()
            seed_database(db)
            warm_sql_count = len(statements)
            assert db.query(Student).count() == 1
            assert db.query(Roadmap).count() == 1
            assert warm_sql_count <= 6, f"Warm restart should only check counts/existing slugs: {warm_sql_count}"
            assert not any(
                s.lstrip().upper().startswith(("INSERT", "UPDATE", "DELETE"))
                for s in statements
            ), f"Warm restart issued unexpected write statements: {statements}"
        finally:
            db.close()
    finally:
        event.remove(engine, "before_execute", count_exec)
        event.remove(engine, "before_cursor_execute", count_sql)
        engine.dispose()


def test_student_and_roadmap_emit_timing_logs_and_bounded_queries(tmp_path, caplog):
    db_file = tmp_path / "timing_test.db"
    engine = create_engine(
        f"sqlite:///{db_file}",
        connect_args={"check_same_thread": False},
        future=True,
    )
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine, future=True)
    Base.metadata.create_all(bind=engine)

    db = TestingSessionLocal()
    seed_database(db)
    db.close()

    def override_get_db():
        session = TestingSessionLocal()
        try:
            yield session
        finally:
            session.close()

    queries = []

    def count_queries(_conn, _cursor, statement, _parameters, _context, _executemany):
        queries.append(statement)

    event.listen(engine, "before_cursor_execute", count_queries)
    prev_override = app.dependency_overrides.get(get_db)
    app.dependency_overrides[get_db] = override_get_db
    try:
        with TestClient(app) as test_client:
            caplog.clear()
            with caplog.at_level(logging.INFO, logger="pathpilot"):
                queries.clear()
                st_resp = test_client.get("/api/students/1")
                assert st_resp.status_code == 200
                st_query_count = len(queries)
                assert st_query_count <= 5, f"GET /api/students/1 ran {st_query_count} queries"

                queries.clear()
                rm_resp = test_client.get("/api/roadmaps/1")
                assert rm_resp.status_code == 200
                rm_query_count = len(queries)
                assert rm_query_count <= 5, f"GET /api/roadmaps/1 ran {rm_query_count} queries"

                # Deterministic resource ordering check
                rm_resp_2 = test_client.get("/api/roadmaps/1")
                assert rm_resp_2.status_code == 200
                assert rm_resp.json()["weekly_milestones"] == rm_resp_2.json()["weekly_milestones"]

        log_text = "\n".join(rec.getMessage() for rec in caplog.records)
        assert "get_student_or_404 student_id=1 db_ms=" in log_text
        assert "serialize_student student_id=1" in log_text
        assert "get_roadmap_detail roadmap_id=1" in log_text
        assert "serialize_ms=" in log_text
    finally:
        event.remove(engine, "before_cursor_execute", count_queries)
        if prev_override is not None:
            app.dependency_overrides[get_db] = prev_override
        else:
            app.dependency_overrides.pop(get_db, None)
        engine.dispose()
