"""API routes for safe in-memory PDF resume skill analysis."""

import io
from pathlib import Path
import re
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile, status
from fastapi.responses import StreamingResponse
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from sqlalchemy.orm import Session

from app.ai_engine.resume_parser import analyze_resume_against_career
from app.config import settings
from app.database.session import get_db
from app.models.models import Skill
from app.schemas.schemas import ResumeAnalyzeResponse
from app.services.career_service import get_career_by_id_or_slug

router = APIRouter(prefix="/api/resume", tags=["Resume Analyzer"])

ALLOWED_CONTENT_TYPES = {"application/pdf", "application/x-pdf", "application/octet-stream", ""}


@router.post("/analyze", response_model=ResumeAnalyzeResponse)
async def analyze_resume(
    file: UploadFile = File(...),
    target_career_slug: str = Form(default="ai-ml-engineer"),
    db: Session = Depends(get_db),
):
    raw_name = Path((file.filename or "").replace("\\", "/")).name
    filename = re.sub(r"[\x00-\x1f\x7f]+", "", raw_name).strip()[:120]
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only PDF resumes (.pdf) are accepted.",
        )

    if (file.content_type or "").lower() not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported file content type '{file.content_type}'. Please upload a PDF file.",
        )

    # Read bounded bytes (+1 byte to detect oversized payloads without loading huge files)
    max_bytes = settings.max_resume_size_bytes
    content = await file.read(max_bytes + 1)
    if len(content) == 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="The uploaded PDF file is empty.",
        )
    if len(content) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"File exceeds the maximum allowed size of {settings.max_resume_size_mb} MB.",
        )

    career = get_career_by_id_or_slug(db, target_career_slug)
    all_skills = db.query(Skill).all()

    try:
        return analyze_resume_against_career(
            filename=filename,
            pdf_bytes=content,
            career=career,
            all_skills=all_skills,
        )
    except ValueError as exc:
        raise HTTPException(
            status_code=422,
            detail=str(exc),
        ) from exc


@router.get("/sample-pdf")
def download_sample_resume_pdf():
    """Generate a clearly labeled sample student resume PDF in memory for demo testing."""
    buffer = io.BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=letter)
    lines = [
        "AARAV SHARMA (SAMPLE STUDENT RESUME - DEMO DATA)",
        "B.Tech Computer Science & Engineering (3rd Year) | github.com/sample-student",
        "",
        "SKILLS",
        "Languages: Python, SQL, JavaScript, HTML, CSS",
        "Libraries & Tools: NumPy, Pandas, Scikit-learn, Git, GitHub, FastAPI",
        "Core Concepts: Statistics, Probability, Data Structures & Algorithms",
        "",
        "PROJECTS",
        "1. Campus Study Helper API - Built REST API endpoints with FastAPI and SQLite",
        "   serving 120+ student queries with automated pytest integration tests.",
        "2. Student Placement Exploratory Analysis - Cleaned 3,000+ rows using Pandas",
        "   and Matplotlib; improved data prep pipeline speed by 35%.",
        "",
        "COURSEWORK",
        "Database Management Systems, Probability & Statistics, Machine Learning Basics",
    ]
    y = 750
    pdf.setFont("Helvetica-Bold", 12)
    pdf.drawString(54, y, lines[0])
    y -= 20
    pdf.setFont("Helvetica", 10)
    for line in lines[1:]:
        if line in {"SKILLS", "PROJECTS", "COURSEWORK"}:
            y -= 8
            pdf.setFont("Helvetica-Bold", 11)
        else:
            pdf.setFont("Helvetica", 10)
        pdf.drawString(54, y, line)
        y -= 16
    pdf.save()
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="sample_student_resume.pdf"'},
    )
