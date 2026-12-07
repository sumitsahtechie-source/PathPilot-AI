"""Service layer for careers, skill requirements, and learning resources."""

from typing import Dict, List, Optional
from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload, selectinload

from app.datasets.career_data import PROFICIENCY_LABELS
from app.models.models import Career, CareerSkillRequirement, LearningResource, Skill


def list_careers(db: Session) -> List[Dict[str, object]]:
    careers = (
        db.query(Career)
        .options(selectinload(Career.skill_requirements).joinedload(CareerSkillRequirement.skill))
        .order_by(Career.id)
        .all()
    )
    results = []
    for c in careers:
        total_hours = sum(req.skill.base_learning_hours for req in c.skill_requirements)
        results.append(
            {
                "id": c.id,
                "slug": c.slug,
                "title": c.title,
                "tagline": c.tagline,
                "description": c.description,
                "skill_count": len(c.skill_requirements),
                "total_base_hours": total_hours,
            }
        )
    return results


def get_career_by_id_or_slug(db: Session, career_identifier: str) -> Career:
    query = db.query(Career).options(
        selectinload(Career.skill_requirements)
        .joinedload(CareerSkillRequirement.skill)
        .selectinload(Skill.resources)
    )
    career = None
    if career_identifier.isdigit():
        career = query.filter(Career.id == int(career_identifier)).first()
    if not career:
        career = query.filter(Career.slug == career_identifier).first()
    if not career:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Career '{career_identifier}' not found.",
        )
    return career


def serialize_career_detail(career: Career) -> Dict[str, object]:
    reqs = sorted(
        career.skill_requirements,
        key=lambda r: (-r.weight, r.phase, r.skill.name),
    )
    requirements_out = []
    resources_out = []
    seen_res_ids = set()

    for req in reqs:
        skill = req.skill
        requirements_out.append(
            {
                "skill_id": skill.id,
                "skill_slug": skill.slug,
                "skill_name": skill.name,
                "category": skill.category,
                "importance": req.importance,
                "weight": req.weight,
                "target_level": req.target_level,
                "target_level_label": PROFICIENCY_LABELS.get(req.target_level, "Intermediate"),
                "phase": req.phase,
                "why_required": req.why_required,
                "prerequisites": list(skill.prerequisites_json or []),
                "base_learning_hours": skill.base_learning_hours,
            }
        )
        for res in skill.resources:
            if res.id not in seen_res_ids:
                seen_res_ids.add(res.id)
                resources_out.append(
                    {
                        "id": res.id,
                        "skill_id": skill.id,
                        "skill_slug": skill.slug,
                        "skill_name": skill.name,
                        "title": res.title,
                        "url": res.url,
                        "resource_type": res.resource_type,
                        "level": res.level,
                        "platform": res.platform,
                        "is_free": res.is_free,
                        "description": res.description,
                    }
                )

    return {
        "id": career.id,
        "slug": career.slug,
        "title": career.title,
        "tagline": career.tagline,
        "description": career.description,
        "suggested_projects": list(career.suggested_projects_json or []),
        "requirements": requirements_out,
        "resources": resources_out,
    }


def list_all_skills(db: Session) -> List[Dict[str, object]]:
    skills = db.query(Skill).order_by(Skill.category, Skill.name).all()
    return [
        {
            "id": s.id,
            "slug": s.slug,
            "name": s.name,
            "category": s.category,
            "description": s.description,
            "base_learning_hours": s.base_learning_hours,
            "prerequisites": list(s.prerequisites_json or []),
        }
        for s in skills
    ]


def list_resources(
    db: Session,
    skill_slug: Optional[str] = None,
    level: Optional[str] = None,
    resource_type: Optional[str] = None,
    search: Optional[str] = None,
) -> List[Dict[str, object]]:
    query = db.query(LearningResource).join(Skill).options(joinedload(LearningResource.skill))

    if skill_slug:
        query = query.filter(Skill.slug == skill_slug)
    if level:
        query = query.filter(LearningResource.level.ilike(level))
    if resource_type:
        query = query.filter(LearningResource.resource_type.ilike(resource_type))
    if search:
        cleaned = search.strip().replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        term = f"%{cleaned}%"
        query = query.filter(
            (LearningResource.title.ilike(term, escape="\\"))
            | (LearningResource.description.ilike(term, escape="\\"))
            | (Skill.name.ilike(term, escape="\\"))
            | (LearningResource.platform.ilike(term, escape="\\"))
        )

    rows = query.order_by(Skill.name, LearningResource.level, LearningResource.title).all()
    return [
        {
            "id": r.id,
            "skill_id": r.skill_id,
            "skill_slug": r.skill.slug,
            "skill_name": r.skill.name,
            "title": r.title,
            "url": r.url,
            "resource_type": r.resource_type,
            "level": r.level,
            "platform": r.platform,
            "is_free": r.is_free,
            "description": r.description,
        }
        for r in rows
    ]
