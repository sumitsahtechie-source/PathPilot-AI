"""API route for real persisted student progress dashboard metrics."""

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.schemas import DashboardResponse
from app.services.dashboard_service import build_student_dashboard

router = APIRouter(prefix="/api", tags=["Dashboard"])


@router.get("/dashboard/{student_id}", response_model=DashboardResponse)
def get_dashboard(student_id: int, db: Session = Depends(get_db)):
    return build_student_dashboard(db, student_id)
