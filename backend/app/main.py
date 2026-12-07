"""FastAPI entry point for PathPilot AI."""

from collections import defaultdict, deque
from contextlib import asynccontextmanager
import logging
import time
from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from app.api import (
    routes_analysis,
    routes_careers,
    routes_dashboard,
    routes_readiness,
    routes_resources,
    routes_resume,
    routes_roadmaps,
    routes_students,
)
from app.config import settings
from app.database.seed import seed_database
from app.database.session import Base, SessionLocal, engine, get_db

logging.basicConfig(level=getattr(logging, settings.log_level.upper(), logging.INFO))
logger = logging.getLogger("pathpilot")

# In-memory sliding-window request timestamps per (client_ip, bucket)
_RATE_BUCKETS: dict[tuple[str, str], deque[float]] = defaultdict(deque)


def reset_rate_limiter() -> None:
    """Clear in-memory rate limit buckets (useful in automated tests)."""
    _RATE_BUCKETS.clear()


def init_db_and_seed() -> None:
    start = time.perf_counter()
    try:
        Base.metadata.create_all(bind=engine)
        schema_ms = (time.perf_counter() - start) * 1000.0

        seed_start = time.perf_counter()
        db = SessionLocal()
        try:
            seed_database(db)
        finally:
            db.close()
        seed_ms = (time.perf_counter() - seed_start) * 1000.0
        total_ms = (time.perf_counter() - start) * 1000.0
        logger.info(
            "Startup DB init complete: create_all_ms=%.1f seed_ms=%.1f total_ms=%.1f",
            schema_ms,
            seed_ms,
            total_ms,
        )
    except Exception:
        logger.exception("Startup database initialization or seeding failed.")
        raise


@asynccontextmanager
async def lifespan(_app: FastAPI):
    init_db_and_seed()
    yield


app = FastAPI(
    title="PathPilot AI API",
    description=(
        "From Your Current Skills to Your Dream Career — Explainable skill-gap analysis, "
        "dependency-aware roadmaps, progress tracking, and resume matching for college students."
    ),
    version="1.0.0",
    lifespan=lifespan,
)

cors_origins = settings.cors_origins_list


@app.middleware("http")
async def security_headers_and_rate_limit(request: Request, call_next):
    path = request.url.path
    client_host = request.client.host if request.client else "unknown"

    # Apply per-IP sliding-window rate limiting (skip health probe & Starlette TestClient)
    if path != "/api/health" and client_host != "testclient":
        now = time.monotonic()
        is_write = request.method in {"POST", "PUT", "PATCH", "DELETE"}
        bucket_name = "write" if is_write else "read"
        limit = (
            max(20, settings.rate_limit_per_minute // 3)
            if is_write
            else settings.rate_limit_per_minute
        )
        key = (client_host, bucket_name)
        q = _RATE_BUCKETS[key]
        while q and now - q[0] >= 60.0:
            q.popleft()
        if len(q) >= limit:
            return JSONResponse(
                status_code=429,
                content={"detail": "Too many requests. Please wait a minute and try again."},
                headers={"Retry-After": "60"},
            )
        q.append(now)

    response = await call_next(request)
    response.headers.setdefault("X-Content-Type-Options", "nosniff")
    response.headers.setdefault("X-Frame-Options", "DENY")
    response.headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
    return response


# Register CORSMiddleware AFTER custom HTTP middleware so it wraps outermost (LIFO)
# and attaches CORS headers even on 429 responses.
app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=("*" not in cors_origins),
    allow_methods=["GET", "POST", "PUT", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)


def _cors_error_headers(request: Request) -> dict[str, str]:
    headers: dict[str, str] = {}
    origin = (request.headers.get("origin") or "").rstrip("/")
    if "*" in cors_origins:
        headers["Access-Control-Allow-Origin"] = "*"
    elif origin and origin in cors_origins:
        headers["Access-Control-Allow-Origin"] = origin
        headers["Vary"] = "Origin"
        headers["Access-Control-Allow-Credentials"] = "true"
    return headers


@app.exception_handler(SQLAlchemyError)
async def sqlalchemy_exception_handler(request: Request, exc: SQLAlchemyError):
    logger.exception("Database error during %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(
        status_code=503,
        content={"detail": "Database is temporarily unavailable. Please try again shortly."},
        headers=_cors_error_headers(request),
    )


@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled server exception during %s %s: %s", request.method, request.url.path, exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "An unexpected internal error occurred. Please try again."},
        headers=_cors_error_headers(request),
    )


@app.get("/api/health", tags=["Health"])
def health_check(db: Session = Depends(get_db)):
    try:
        db.execute(text("SELECT 1"))
    except Exception:
        logger.exception("Database health check failed.")
        return JSONResponse(
            status_code=503,
            content={"status": "unhealthy", "app": settings.app_name, "version": "1.0.0"},
        )
    return {"status": "ok", "app": settings.app_name, "version": "1.0.0"}


app.include_router(routes_students.router)
app.include_router(routes_careers.router)
app.include_router(routes_analysis.router)
app.include_router(routes_roadmaps.router)
app.include_router(routes_dashboard.router)
app.include_router(routes_resources.router)
app.include_router(routes_resume.router)
app.include_router(routes_readiness.router)
