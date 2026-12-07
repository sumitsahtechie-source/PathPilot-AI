
"""Service layer for roadmap generation, retrieval, and progress tracking."""

from collections import defaultdict
from datetime import datetime, timezone
import logging
import time
from typing import Dict, List

from fastapi import HTTPException, status
from sqlalchemy.orm import Session, joinedload, selectinload

from app.ai_engine.analyzer import analyze_skill_gaps
from app.ai_engine.roadmap_generator import generate_adaptive_roadmap_plan
from app.models.models import (
    Career,
    CareerSkillRequirement,
    Progress,
    Roadmap,
    RoadmapTask,
    Skill,
    Student,
)
from app.schemas.schemas import ProgressUpdateRequest, RoadmapGenerateRequest
from app.services.career_service import get_career_by_id_or_slug
from app.services.student_service import get_student_or_404, get_student_skill_map

logger = logging.getLogger("pathpilot")


def create_roadmap_for_student(
    db: Session,
    payload: RoadmapGenerateRequest
) -> Dict[str, object]:
    gen_start = time.perf_counter()

    student = get_student_or_404(db, payload.student_id)
    career_slug = payload.target_career_slug or student.target_career.slug
    career = get_career_by_id_or_slug(db, career_slug)

    daily_hours = payload.daily_hours or student.daily_hours
    timeline_weeks = payload.timeline_weeks or student.timeline_weeks
    learning_style = payload.learning_style or student.learning_style

    # Sync student's target career and preferences
    if career.id != student.target_career_id:
        student.target_career_id = career.id

    if payload.daily_hours is not None:
        student.daily_hours = payload.daily_hours

    if payload.timeline_weeks is not None:
        student.timeline_weeks = payload.timeline_weeks

    if payload.learning_style is not None:
        student.learning_style = payload.learning_style

    all_careers = (
        db.query(Career)
        .options(
            selectinload(Career.skill_requirements)
            .joinedload(CareerSkillRequirement.skill)
        )
        .all()
    )

    skill_map = get_student_skill_map(student)

    analysis = analyze_skill_gaps(
        career,
        skill_map,
        all_careers
    )

    plan = generate_adaptive_roadmap_plan(
        student=student,
        career=career,
        analysis=analysis,
        daily_hours=daily_hours,
        timeline_weeks=timeline_weeks,
        learning_style=learning_style,
    )

    roadmap = Roadmap(
        student_id=student.id,
        career_id=career.id,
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

    # Create all roadmap tasks in a single batch
    created_tasks: List[RoadmapTask] = []

    for task_data in plan["tasks"]:
        created_tasks.append(
            RoadmapTask(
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
        )

    db.add_all(created_tasks)
    db.flush()

    # Create progress records in a single batch
    db.add_all(
        [
            Progress(
                student_id=student.id,
                roadmap_id=roadmap.id,
                task_id=task.id,
                completed=False,
            )
            for task in created_tasks
        ]
    )

    db.commit()
    gen_ms = (time.perf_counter() - gen_start) * 1000.0
    logger.info(
        "create_roadmap_for_student student_id=%s roadmap_id=%s tasks=%d total_ms=%.1f",
        student.id,
        roadmap.id,
        len(created_tasks),
        gen_ms,
    )

    return get_roadmap_detail(db, roadmap.id)


def get_roadmap_detail(
    db: Session,
    roadmap_id: int
) -> Dict[str, object]:
    db_start = time.perf_counter()
    roadmap = (
        db.query(Roadmap)
        .options(
            joinedload(Roadmap.student),
            joinedload(Roadmap.career),
            selectinload(Roadmap.tasks)
            .joinedload(RoadmapTask.skill)
            .selectinload(Skill.resources),
            selectinload(Roadmap.progress_records),
        )
        .filter(Roadmap.id == roadmap_id)
        .first()
    )
    db_ms = (time.perf_counter() - db_start) * 1000.0

    if not roadmap:
        logger.info("get_roadmap_detail roadmap_id=%s db_ms=%.1f found=False", roadmap_id, db_ms)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Roadmap with id={roadmap_id} not found.",
        )

    ser_start = time.perf_counter()

    progress_by_task = {
        p.task_id: p for p in roadmap.progress_records
    }

    weeks_map: Dict[int, List[Dict[str, object]]] = defaultdict(list)

    completed_count = 0
    total_tasks = len(roadmap.tasks)

    for task in sorted(
        roadmap.tasks,
        key=lambda t: t.order_index
    ):

        prog = progress_by_task.get(task.id)
        is_completed = bool(prog.completed) if prog else False

        if is_completed:
            completed_count += 1

        resources_out = []

        if task.skill:
            for resource in sorted(task.skill.resources, key=lambda r: r.id)[:3]:
                resources_out.append(
                    {
                        "id": resource.id,
                        "skill_id": task.skill.id,
                        "skill_slug": task.skill.slug,
                        "skill_name": task.skill.name,
                        "title": resource.title,
                        "url": resource.url,
                        "resource_type": resource.resource_type,
                        "level": resource.level,
                        "platform": resource.platform,
                        "is_free": resource.is_free,
                        "description": resource.description,
                    }
                )

        task_dict = {
            "id": task.id,
            "roadmap_id": roadmap.id,
            "skill_id": task.skill_id,
            "skill_slug": task.skill.slug if task.skill else None,
            "skill_name": task.skill.name if task.skill else None,
            "week_number": task.week_number,
            "day_number": task.day_number,
            "phase": task.phase,
            "title": task.title,
            "description": task.description,
            "task_type": task.task_type,
            "practice_exercise": task.practice_exercise,
            "estimated_hours": task.estimated_hours,
            "priority": task.priority,
            "order_index": task.order_index,
            "completed": is_completed,
            "completed_at": prog.completed_at if prog else None,
            "notes": prog.notes if prog else None,
            "resources": resources_out,
        }

        weeks_map[task.week_number].append(task_dict)

    weekly_milestones = []

    for week_num in sorted(weeks_map.keys()):

        week_tasks = weeks_map[week_num]

        week_completed = sum(
            1 for task in week_tasks if task["completed"]
        )

        week_hours = round(
            sum(
                float(task["estimated_hours"])
                for task in week_tasks
            ),
            1,
        )

        phases = [task["phase"] for task in week_tasks]
        dominant_phase = max(set(phases), key=phases.count)

        skill_names = list(
            dict.fromkeys(
                task["skill_name"]
                for task in week_tasks
                if task["skill_name"]
            )
        )

        goal = (
            f"Master {', '.join(skill_names[:2])}"
            if skill_names
            else "Complete capstone portfolio project deliverables"
        )

        weekly_milestones.append(
            {
                "week_number": week_num,
                "phase": dominant_phase,
                "goal": goal,
                "total_hours": week_hours,
                "completed_tasks": week_completed,
                "total_tasks": len(week_tasks),
                "tasks": week_tasks,
            }
        )

    completion_pct = (
        round((completed_count / total_tasks) * 100.0, 1)
        if total_tasks > 0
        else 0.0
    )

    summary = roadmap.summary_json or {}

    result = {
        "id": roadmap.id,
        "student_id": roadmap.student_id,
        "student_name": roadmap.student.name,
        "career_id": roadmap.career_id,
        "career_slug": roadmap.career.slug,
        "career_title": roadmap.career.title,
        "title": roadmap.title,
        "total_weeks": roadmap.total_weeks,
        "daily_hours": roadmap.daily_hours,
        "total_estimated_hours": roadmap.total_estimated_hours,
        "readiness_at_generation": roadmap.readiness_at_generation,
        "learning_sequence": summary.get("learning_sequence", []),
        "phase_summaries": summary.get("phase_summaries", []),
        "recommended_projects": summary.get("recommended_projects", []),
        "pace_note": summary.get("pace_note", ""),
        "weekly_milestones": weekly_milestones,
        "total_tasks": total_tasks,
        "completed_tasks": completed_count,
        "completion_percentage": completion_pct,
        "created_at": roadmap.created_at,
    }
    ser_ms = (time.perf_counter() - ser_start) * 1000.0
    logger.info(
        "get_roadmap_detail roadmap_id=%s tasks=%d db_ms=%.1f serialize_ms=%.1f",
        roadmap_id,
        total_tasks,
        db_ms,
        ser_ms,
    )
    return result


def update_task_progress(
    db: Session,
    payload: ProgressUpdateRequest
) -> Dict[str, object]:

    student = (
        db.query(Student)
        .filter(Student.id == payload.student_id)
        .first()
    )

    if not student:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found.",
        )

    task = (
        db.query(RoadmapTask)
        .filter(
            RoadmapTask.id == payload.task_id,
            RoadmapTask.roadmap_id == payload.roadmap_id,
        )
        .first()
    )

    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=(
                f"Task id={payload.task_id} not found "
                f"in roadmap id={payload.roadmap_id}."
            ),
        )

    prog = (
        db.query(Progress)
        .filter(
            Progress.student_id == payload.student_id,
            Progress.task_id == payload.task_id,
        )
        .first()
    )

    now = datetime.now(timezone.utc)

    if not prog:
        prog = Progress(
            student_id=payload.student_id,
            roadmap_id=payload.roadmap_id,
            task_id=payload.task_id,
            completed=payload.completed,
            completed_at=now if payload.completed else None,
            notes=payload.notes,
        )
        db.add(prog)

    else:
        prog.completed = payload.completed
        prog.completed_at = now if payload.completed else None

        if payload.notes is not None:
            prog.notes = payload.notes

    db.commit()
    db.refresh(prog)

    all_tasks = (
        db.query(RoadmapTask)
        .filter(RoadmapTask.roadmap_id == payload.roadmap_id)
        .count()
    )

    completed_tasks = (
        db.query(Progress)
        .filter(
            Progress.student_id == payload.student_id,
            Progress.roadmap_id == payload.roadmap_id,
            Progress.completed.is_(True),
        )
        .count()
    )

    pct = (
        round((completed_tasks / all_tasks) * 100.0, 1)
        if all_tasks > 0
        else 0.0
    )

    return {
        "student_id": payload.student_id,
        "roadmap_id": payload.roadmap_id,
        "task_id": payload.task_id,
        "completed": prog.completed,
        "completed_at": prog.completed_at,
        "roadmap_completion_percentage": pct,
        "completed_tasks": completed_tasks,
        "total_tasks": all_tasks,
    }

