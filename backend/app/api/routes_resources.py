"""API route for the curated Learning Resource Library."""

from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.schemas import LearningResourceOut
from app.services.career_service import list_resources

router = APIRouter(prefix="/api", tags=["Learning Resources"])


@router.get("/resources", response_model=List[LearningResourceOut])
def get_resources(
    skill: Optional[str] = Query(default=None, description="Filter by skill slug"),
    level: Optional[str] = Query(default=None, description="Filter by Beginner, Intermediate, or Advanced"),
    resource_type: Optional[str] = Query(default=None, description="Filter by Documentation, Course, Practice, or Guide"),
    search: Optional[str] = Query(default=None, max_length=100, description="Search title, platform, or skill"),
    db: Session = Depends(get_db),
):
    return list_resources(
        db=db,
        skill_slug=skill,
        level=level,
        resource_type=resource_type,
        search=search,
    )
