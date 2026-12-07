"""Service layer for student profiles and skill mappings."""

import logging
import time
from typing import Dict, List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload, load_only, selectinload

from app.datasets.career_data import PROFICIENCY_LABELS
from app.models.models import Career, Roadmap, Skill, Student, StudentSkill
from app.schemas.schemas import StudentCreateRequest

logger = logging.getLogger("pathpilot")


def get_student_or_404(db: Session, student_id: int) -> Student:
    db_start = time.perf_counter()
    student = (
        db.query(Student)
        .options(
            joinedload(Student.target_career),
            selectinload(Student.skills).joinedload(StudentSkill.skill),
            selectinload(Student.roadmaps).load_only(Roadmap.id, Roadmap.student_id),
        )
        .filter(Student.id == student_id)
        .first()
    )
    db_ms = (time.perf_counter() - db_start) * 1000.0
    logger.info("get_student_or_404 student_id=%s db_ms=%.1f found=%s", student_id, db_ms, bool(student))
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with id={student_id} not found.",
        )
    return student


def serialize_student(student: Student) -> Dict[str, object]:
    ser_start = time.perf_counter()
    latest_roadmap_id: Optional[int] = None
    if student.roadmaps:
        latest_roadmap = max(student.roadmaps, key=lambda r: r.id)
        latest_roadmap_id = latest_roadmap.id

    skills_out = [
        {
            "skill_id": ss.skill.id,
            "skill_slug": ss.skill.slug,
            "skill_name": ss.skill.name,
            "category": ss.skill.category,
            "proficiency_level": ss.proficiency_level,
            "proficiency_label": PROFICIENCY_LABELS.get(ss.proficiency_level, "Beginner"),
        }
        for ss in sorted(student.skills, key=lambda s: s.skill.name)
    ]

    result = {
        "id": student.id,
        "name": student.name,
        "degree": student.degree,
        "branch": student.branch,
        "academic_year": student.academic_year,
        "target_career_id": student.target_career.id,
        "target_career_slug": student.target_career.slug,
        "target_career_title": student.target_career.title,
        "daily_hours": student.daily_hours,
        "learning_style": student.learning_style,
        "timeline_weeks": student.timeline_weeks,
        "is_sample": student.is_sample,
        "skills": skills_out,
        "latest_roadmap_id": latest_roadmap_id,
        "created_at": student.created_at,
        "updated_at": student.updated_at,
    }
    ser_ms = (time.perf_counter() - ser_start) * 1000.0
    logger.info(
        "serialize_student student_id=%s skills=%d serialize_ms=%.1f",
        student.id,
        len(skills_out),
        ser_ms,
    )
    return result


def create_student_profile(db: Session, payload: StudentCreateRequest) -> Dict[str, object]:
    career = db.query(Career).filter(Career.slug == payload.target_career_slug).first()
    if not career:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target career '{payload.target_career_slug}' not found.",
        )

    slug_to_skill = {s.slug: s for s in db.query(Skill).all()}
    unknown_slugs = [item.skill_slug for item in payload.skills if item.skill_slug not in slug_to_skill]
    if unknown_slugs:
        raise HTTPException(
            status_code=422,
            detail=f"Unknown skill slugs provided: {', '.join(unknown_slugs)}",
        )

    student = Student(
        name=payload.name,
        degree=payload.degree,
        branch=payload.branch,
        academic_year=payload.academic_year,
        target_career_id=career.id,
        daily_hours=payload.daily_hours,
        learning_style=payload.learning_style,
        timeline_weeks=payload.timeline_weeks,
        is_sample=False,
    )
    db.add(student)
    db.flush()

    dedup_skills: Dict[str, int] = {}
    for item in payload.skills:
        dedup_skills[item.skill_slug] = item.proficiency_level

    for slug, level in dedup_skills.items():
        db.add(
            StudentSkill(
                student_id=student.id,
                skill_id=slug_to_skill[slug].id,
                proficiency_level=level,
            )
        )

    db.commit()
    db.refresh(student)
    created = get_student_or_404(db, student.id)
    return serialize_student(created)


def update_student_profile(db: Session, student_id: int, payload: StudentCreateRequest) -> Dict[str, object]:
    student = get_student_or_404(db, student_id)
    career = db.query(Career).filter(Career.slug == payload.target_career_slug).first()
    if not career:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Target career '{payload.target_career_slug}' not found.",
        )

    slug_to_skill = {s.slug: s for s in db.query(Skill).all()}
    unknown_slugs = [item.skill_slug for item in payload.skills if item.skill_slug not in slug_to_skill]
    if unknown_slugs:
        raise HTTPException(
            status_code=422,
            detail=f"Unknown skill slugs provided: {', '.join(unknown_slugs)}",
        )

    student.name = payload.name
    student.degree = payload.degree
    student.branch = payload.branch
    student.academic_year = payload.academic_year
    student.target_career_id = career.id
    student.daily_hours = payload.daily_hours
    student.learning_style = payload.learning_style
    student.timeline_weeks = payload.timeline_weeks
    student.is_sample = False

    db.query(StudentSkill).filter(StudentSkill.student_id == student.id).delete()
    dedup_skills = {item.skill_slug: item.proficiency_level for item in payload.skills}
    for slug, level in dedup_skills.items():
        db.add(
            StudentSkill(
                student_id=student.id,
                skill_id=slug_to_skill[slug].id,
                proficiency_level=level,
            )
        )

    db.commit()
    updated = get_student_or_404(db, student.id)
    return serialize_student(updated)


def get_student_skill_map(student: Student) -> Dict[str, int]:
    return {ss.skill.slug: ss.proficiency_level for ss in student.skills}
