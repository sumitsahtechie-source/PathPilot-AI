"""API routes for careers, skill requirements, and skill catalog."""

from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.schemas.schemas import CareerDetailOut, CareerSummaryOut, SkillItemOut
from app.services.career_service import (
    get_career_by_id_or_slug,
    list_all_skills,
    list_careers,
    serialize_career_detail,
)

router = APIRouter(prefix="/api", tags=["Careers & Skills"])


@router.get("/careers", response_model=List[CareerSummaryOut])
def get_careers(db: Session = Depends(get_db)):
    return list_careers(db)


@router.get("/careers/{career_id}", response_model=CareerDetailOut)
def get_career_detail(career_id: str, db: Session = Depends(get_db)):
    career = get_career_by_id_or_slug(db, career_id)
    return serialize_career_detail(career)


@router.get("/skills", response_model=List[SkillItemOut])
def get_skills(db: Session = Depends(get_db)):
    return list_all_skills(db)
