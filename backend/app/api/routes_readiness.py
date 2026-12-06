"""API routes for practical internship readiness checklist."""

from collections import defaultdict
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.datasets.career_data import INTERNSHIP_READINESS_CHECKLIST
from app.models.models import InternshipCheck, Student
from app.schemas.schemas import InternshipReadinessResponse, InternshipToggleRequest

router = APIRouter(prefix="/api", tags=["Internship Readiness"])


@router.get("/internship-readiness", response_model=InternshipReadinessResponse)
def get_internship_readiness(
    student_id: Optional[int] = Query(default=None),
    db: Session = Depends(get_db),
):
    completed_keys = set()
    if student_id is not None:
        student = db.query(Student).filter(Student.id == student_id).first()
        if not student:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Student with id={student_id} not found.",
            )
        rows = (
            db.query(InternshipCheck)
            .filter(InternshipCheck.student_id == student_id, InternshipCheck.completed.is_(True))
            .all()
        )
        completed_keys = {r.item_key for r in rows}

    items: List[Dict[str, object]] = []
    categories: Dict[str, List[Dict[str, object]]] = defaultdict(list)

    for entry in INTERNSHIP_READINESS_CHECKLIST:
        item = {
            **entry,
            "completed": entry["key"] in completed_keys,
        }
        items.append(item)
        categories[entry["category"]].append(item)

    total = len(items)
    completed_cnt = sum(1 for item in items if item["completed"])
    pct = round((completed_cnt / total) * 100.0, 1) if total > 0 else 0.0

    return {
        "student_id": student_id,
        "total_items": total,
        "completed_items": completed_cnt,
        "readiness_percentage": pct,
        "categories": dict(categories),
        "items": items,
    }


@router.post("/internship-readiness/toggle", response_model=InternshipReadinessResponse)
def toggle_internship_item(payload: InternshipToggleRequest, db: Session = Depends(get_db)):
    valid_keys = {entry["key"] for entry in INTERNSHIP_READINESS_CHECKLIST}
    if payload.item_key not in valid_keys:
        raise HTTPException(
            status_code=422,
            detail=f"Unknown checklist key '{payload.item_key}'.",
        )

    student = db.query(Student).filter(Student.id == payload.student_id).first()
    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Student with id={payload.student_id} not found.",
        )

    existing = (
        db.query(InternshipCheck)
        .filter(
            InternshipCheck.student_id == payload.student_id,
            InternshipCheck.item_key == payload.item_key,
        )
        .first()
    )
    if existing:
        existing.completed = payload.completed
    else:
        db.add(
            InternshipCheck(
                student_id=payload.student_id,
                item_key=payload.item_key,
                completed=payload.completed,
            )
        )
    db.commit()

    return get_internship_readiness(student_id=payload.student_id, db=db)
