"""API routes for personalized roadmaps and task progress updates."""

from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.schemas import (
    ProgressUpdateRequest,
    ProgressUpdateResponse,
    RoadmapGenerateRequest,
    RoadmapOut,
)
from app.services.roadmap_service import (
    create_roadmap_for_student,
    get_roadmap_detail,
    update_task_progress,
)

router = APIRouter(prefix="/api", tags=["Roadmaps & Progress"])


@router.post("/roadmaps/generate", response_model=RoadmapOut, status_code=status.HTTP_201_CREATED)
def generate_roadmap(payload: RoadmapGenerateRequest, db: Session = Depends(get_db)):
    return create_roadmap_for_student(db, payload)


@router.get("/roadmaps/{roadmap_id}", response_model=RoadmapOut)
def get_roadmap(roadmap_id: int, db: Session = Depends(get_db)):
    return get_roadmap_detail(db, roadmap_id)


@router.post("/progress", response_model=ProgressUpdateResponse)
def update_progress(payload: ProgressUpdateRequest, db: Session = Depends(get_db)):
    return update_task_progress(db, payload)
