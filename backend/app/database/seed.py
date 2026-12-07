"""Idempotent database initialization and seeding for PathPilot AI."""

from datetime import datetime, timezone
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from app.datasets.career_data import CAREERS_DATA, SKILLS_DATA
from app.models.models import (
    Career,
    CareerSkillRequirement,
    InternshipCheck,
    LearningResource,
    Progress,
    Roadmap,
    RoadmapTask,
    Skill,
    Student,
    StudentSkill,
)
from app.ai_engine.analyzer import analyze_skill_gaps
from app.ai_engine.roadmap_generator import generate_adaptive_roadmap_plan


def seed_database(db: Session) -> None:
    """Populate skills, learning resources, careers, requirements, and a clearly labeled sample student."""
    # 1. Upsert Skills and Learning Resources
    slug_to_skill = {s.slug: s for s in db.query(Skill).all()}

    for skill_item in SKILLS_DATA:
        skill = slug_to_skill.get(skill_item["slug"])
        if not skill:
            skill = Skill(
                slug=skill_item["slug"],
                name=skill_item["name"],
                category=skill_item["category"],
                description=skill_item["description"],
                base_learning_hours=skill_item["base_learning_hours"],
                prerequisites_json=skill_item["prerequisites"],
                aliases_json=skill_item["aliases"],
            )
            db.add(skill)
            db.flush()
            slug_to_skill[skill.slug] = skill

            for res in skill_item["resources"]:
                db.add(
                    LearningResource(
                        skill_id=skill.id,
                        title=res["title"],
                        url=res["url"],
                        resource_type=res["resource_type"],
                        level=res["level"],
                        platform=res["platform"],
                        is_free=res["is_free"],
                        description=res["description"],
                    )
                )

    db.flush()

    # 2. Upsert Careers and CareerSkillRequirements
    slug_to_career = {c.slug: c for c in db.query(Career).all()}
    for career_item in CAREERS_DATA:
        career = slug_to_career.get(career_item["slug"])
        if not career:
            career = Career(
                slug=career_item["slug"],
                title=career_item["title"],
                tagline=career_item["tagline"],
                description=career_item["description"],
                suggested_projects_json=career_item["suggested_projects"],
            )
            db.add(career)
            db.flush()
            slug_to_career[career.slug] = career

            for req in career_item["requirements"]:
                skill = slug_to_skill[req["skill_slug"]]
                db.add(
                    CareerSkillRequirement(
                        career_id=career.id,
                        skill_id=skill.id,
                        importance=req["importance"],
                        weight=req["weight"],
                        target_level=req["target_level"],
                        phase=req["phase"],
                        why_required=req["why_required"],
                    )
                )

    db.commit()

    # 3. Seed one clearly labeled sample student if no students exist yet
    if db.query(Student).count() == 0:
        ai_career = db.query(Career).filter(Career.slug == "ai-ml-engineer").first()
        if ai_career:
            sample_student = Student(
                name="Aarav Sharma (Sample Demo)",
                degree="B.Tech",
                branch="Computer Science & Engineering",
                academic_year="3rd Year",
                target_career_id=ai_career.id,
                daily_hours=2.5,
                learning_style="hands-on",
                timeline_weeks=12,
                is_sample=True,
            )
            db.add(sample_student)
            db.flush()

            sample_levels = {
                "python": 2,
                "git-github": 2,
                "numpy-pandas": 1,
                "sql": 1,
                "statistics-probability": 1,
            }
            for slug, level in sample_levels.items():
                sk = slug_to_skill.get(slug)
                if sk:
                    db.add(
                        StudentSkill(
                            student_id=sample_student.id,
                            skill_id=sk.id,
                            proficiency_level=level,
                        )
                    )

            db.flush()
            db.refresh(sample_student)

            all_careers = (
                db.query(Career)
                .options(selectinload(Career.skill_requirements).joinedload(CareerSkillRequirement.skill))
                .all()
            )
            analysis = analyze_skill_gaps(ai_career, sample_levels, all_careers)
            plan = generate_adaptive_roadmap_plan(
                student=sample_student,
                career=ai_career,
                analysis=analysis,
                daily_hours=sample_student.daily_hours,
                timeline_weeks=sample_student.timeline_weeks,
                learning_style=sample_student.learning_style,
            )

            roadmap = Roadmap(
                student_id=sample_student.id,
                career_id=ai_career.id,
                title=plan["title"],
                total_weeks=plan["total_weeks"],
                daily_hours=plan["daily_hours"],
                total_estimated_hours=plan["total_estimated_hours"],
                readiness_at_generation=plan["readiness_at_generation"],
                summary_json={
                    "learning_sequence": plan["learning_sequence"],
                    "phase_summaries": plan["phase_summaries"],
                    "recommended_projects": plan["recommended_projects"],
                    "pace_note": plan["pace_note"],
                },
            )
            db.add(roadmap)
            db.flush()

            created_tasks = []
            for task_data in plan["tasks"]:
                task = RoadmapTask(
                    roadmap_id=roadmap.id,
                    skill_id=task_data["skill_id"],
                    week_number=task_data["week_number"],
                    day_number=task_data["day_number"],
                    phase=task_data["phase"],
                    title=task_data["title"],
                    description=task_data["description"],
                    task_type=task_data["task_type"],
                    practice_exercise=task_data["practice_exercise"],
                    estimated_hours=task_data["estimated_hours"],
                    priority=task_data["priority"],
                    order_index=task_data["order_index"],
                )
                db.add(task)
                db.flush()
                created_tasks.append(task)

            # Mark first 2 tasks completed for the sample demo student so Dashboard has real stored history
            now = datetime.now(timezone.utc)
            for idx, task in enumerate(created_tasks):
                db.add(
                    Progress(
                        student_id=sample_student.id,
                        roadmap_id=roadmap.id,
                        task_id=task.id,
                        completed=(idx < 2),
                        completed_at=now if idx < 2 else None,
                    )
                )

            for key in ["dsa_fundamentals", "prog_clean_code", "github_polished"]:
                db.add(
                    InternshipCheck(
                        student_id=sample_student.id,
                        item_key=key,
                        completed=True,
                    )
                )

            try:
                db.commit()
            except IntegrityError:
                db.rollback()
