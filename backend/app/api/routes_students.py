"""API routes for student assessment profiles."""

from typing import List
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session, joinedload, load_only, selectinload

from app.database.session import get_db
from app.models.models import Roadmap, Student, StudentSkill
from app.schemas.schemas import StudentCreateRequest, StudentOut
from app.services.student_service import (
    create_student_profile,
    get_student_or_404,
    serialize_student,
    update_student_profile,
)

router = APIRouter(prefix="/api/students", tags=["Students"])


@router.get("", response_model=List[StudentOut])
def list_students(db: Session = Depends(get_db)):
    """Return only public sample demo student profiles to prevent user profile enumeration."""
    students = (
        db.query(Student)
        .options(
            joinedload(Student.target_career),
            selectinload(Student.skills).joinedload(StudentSkill.skill),
            selectinload(Student.roadmaps).load_only(Roadmap.id, Roadmap.student_id),
        )
        .filter(Student.is_sample.is_(True))
        .order_by(Student.id.desc())
        .all()
    )
    return [serialize_student(s) for s in students]


@router.post("", response_model=StudentOut, status_code=status.HTTP_201_CREATED)
def create_student(payload: StudentCreateRequest, db: Session = Depends(get_db)):
    return create_student_profile(db, payload)


@router.get("/{student_id}", response_model=StudentOut)
def get_student(student_id: int, db: Session = Depends(get_db)):
    student = get_student_or_404(db, student_id)
    return serialize_student(student)


@router.put("/{student_id}", response_model=StudentOut)
def update_student(student_id: int, payload: StudentCreateRequest, db: Session = Depends(get_db)):
    return update_student_profile(db, student_id, payload)
