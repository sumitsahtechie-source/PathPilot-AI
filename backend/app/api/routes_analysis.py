"""API routes for skill-gap analysis and career comparison."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session, joinedload, selectinload

from app.ai_engine.analyzer import analyze_skill_gaps
from app.ai_engine.career_comparator import compare_two_careers
from app.database.session import get_db
from app.models.models import Career, CareerSkillRequirement
from app.schemas.schemas import (
    CareerCompareRequest,
    CareerCompareResponse,
    SkillAnalysisRequest,
    SkillAnalysisResponse,
)
from app.services.career_service import get_career_by_id_or_slug
from app.services.student_service import get_student_or_404, get_student_skill_map

router = APIRouter(prefix="/api", tags=["AI Analysis & Comparison"])


@router.post("/analyze-skills", response_model=SkillAnalysisResponse)
def analyze_skills(payload: SkillAnalysisRequest, db: Session = Depends(get_db)):
    student = None
    if payload.student_id is not None:
        student = get_student_or_404(db, payload.student_id)

    career_slug = payload.target_career_slug or (student.target_career.slug if student else None)
    if not career_slug:
        raise HTTPException(
            status_code=422,
            detail="Provide either target_career_slug or a valid student_id.",
        )

    career = get_career_by_id_or_slug(db, career_slug)

    if payload.skills is not None:
        skill_map = {item.skill_slug: item.proficiency_level for item in payload.skills}
    elif student is not None:
        skill_map = get_student_skill_map(student)
    else:
        skill_map = {}

    all_careers = (
        db.query(Career)
        .options(selectinload(Career.skill_requirements).joinedload(CareerSkillRequirement.skill))
        .all()
    )
    return analyze_skill_gaps(career, skill_map, all_careers)


@router.post("/career/compare", response_model=CareerCompareResponse)
def compare_careers(payload: CareerCompareRequest, db: Session = Depends(get_db)):
    if payload.career_a_slug == payload.career_b_slug:
        raise HTTPException(
            status_code=422,
            detail="Please choose two different career paths to compare.",
        )

    career_a = get_career_by_id_or_slug(db, payload.career_a_slug)
    career_b = get_career_by_id_or_slug(db, payload.career_b_slug)

    daily_hours = payload.daily_hours
    if payload.skills is not None:
        skill_map = {item.skill_slug: item.proficiency_level for item in payload.skills}
    elif payload.student_id is not None:
        student = get_student_or_404(db, payload.student_id)
        skill_map = get_student_skill_map(student)
        daily_hours = student.daily_hours
    else:
        skill_map = {}

    all_careers = (
        db.query(Career)
        .options(selectinload(Career.skill_requirements).joinedload(CareerSkillRequirement.skill))
        .all()
    )
    return compare_two_careers(career_a, career_b, skill_map, all_careers, daily_hours)
