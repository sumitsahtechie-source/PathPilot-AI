"""Service layer for computing real persisted student dashboard metrics."""

from collections import defaultdict
from typing import Dict, List
from sqlalchemy.orm import Session, joinedload, selectinload

from app.ai_engine.analyzer import analyze_skill_gaps
from app.models.models import Career, CareerSkillRequirement, Progress, Roadmap, RoadmapTask
from app.services.student_service import get_student_or_404, get_student_skill_map


def build_student_dashboard(db: Session, student_id: int) -> Dict[str, object]:
    student = get_student_or_404(db, student_id)
    all_careers = (
        db.query(Career)
        .options(selectinload(Career.skill_requirements).joinedload(CareerSkillRequirement.skill))
        .all()
    )
    target_career = next(c for c in all_careers if c.id == student.target_career_id)
    base_skill_map = get_student_skill_map(student)

    # Load latest roadmap & persisted progress
    active_roadmap = (
        db.query(Roadmap)
        .options(
            selectinload(Roadmap.tasks).joinedload(RoadmapTask.skill),
            selectinload(Roadmap.progress_records),
        )
        .filter(Roadmap.student_id == student.id, Roadmap.career_id == target_career.id)
        .order_by(Roadmap.id.desc())
        .first()
    )
    if not active_roadmap and student.roadmaps:
        latest_id = max(r.id for r in student.roadmaps)
        active_roadmap = (
            db.query(Roadmap)
            .options(
                selectinload(Roadmap.tasks).joinedload(RoadmapTask.skill),
                selectinload(Roadmap.progress_records),
            )
            .filter(Roadmap.id == latest_id)
            .first()
        )

    effective_skill_map = dict(base_skill_map)
    weekly_series: List[Dict[str, object]] = []
    phase_breakdown: List[Dict[str, object]] = []
    recent_completed: List[Dict[str, object]] = []
    tasks_total = 0
    tasks_completed = 0
    hours_completed = 0.0
    hours_remaining = 0.0
    weekly_completion_rate = 0.0

    if active_roadmap:
        progress_by_task = {p.task_id: p for p in active_roadmap.progress_records}
        tasks_total = len(active_roadmap.tasks)

        # Track per-skill roadmap progress to update effective skill mastery transparently
        skill_task_totals: Dict[str, int] = defaultdict(int)
        skill_task_done: Dict[str, int] = defaultdict(int)

        week_buckets: Dict[int, Dict[str, float]] = defaultdict(
            lambda: {"planned": 0, "completed": 0, "planned_hrs": 0.0, "done_hrs": 0.0}
        )
        phase_buckets: Dict[str, Dict[str, int]] = defaultdict(lambda: {"completed": 0, "remaining": 0})

        completed_records = []
        for task in active_roadmap.tasks:
            prog = progress_by_task.get(task.id)
            is_done = bool(prog and prog.completed)
            est = float(task.estimated_hours)

            week_buckets[task.week_number]["planned"] += 1
            week_buckets[task.week_number]["planned_hrs"] += est

            if is_done:
                tasks_completed += 1
                hours_completed += est
                week_buckets[task.week_number]["completed"] += 1
                week_buckets[task.week_number]["done_hrs"] += est
                phase_buckets[task.phase]["completed"] += 1
                completed_records.append((prog.completed_at, task))
            else:
                hours_remaining += est
                phase_buckets[task.phase]["remaining"] += 1

            if task.skill:
                skill_task_totals[task.skill.slug] += 1
                if is_done:
                    skill_task_done[task.skill.slug] += 1

        # Advance effective proficiency proportionally when roadmap tasks for a skill are completed
        target_levels_by_slug = {req.skill.slug: req.target_level for req in target_career.skill_requirements}
        for slug, total_cnt in skill_task_totals.items():
            done_cnt = skill_task_done.get(slug, 0)
            if done_cnt > 0 and slug in target_levels_by_slug:
                base_lvl = effective_skill_map.get(slug, 0)
                target_lvl = target_levels_by_slug[slug]
                if base_lvl < target_lvl:
                    ratio = done_cnt / float(total_cnt)
                    gained = round((target_lvl - base_lvl) * ratio)
                    effective_skill_map[slug] = min(4, max(base_lvl, base_lvl + gained))

        for wk in sorted(week_buckets.keys()):
            b = week_buckets[wk]
            rate = round((b["completed"] / b["planned"]) * 100.0, 1) if b["planned"] > 0 else 0.0
            weekly_series.append(
                {
                    "week": f"Week {wk}",
                    "planned_tasks": int(b["planned"]),
                    "completed_tasks": int(b["completed"]),
                    "completion_rate": rate,
                    "planned_hours": round(b["planned_hrs"], 1),
                    "completed_hours": round(b["done_hrs"], 1),
                }
            )

        # Weekly completion rate: average completion rate across active weeks (weeks with >=1 completed or Week 1)
        active_weeks = [w for w in weekly_series if w["completed_tasks"] > 0]
        if active_weeks:
            weekly_completion_rate = round(
                sum(w["completion_rate"] for w in active_weeks) / len(active_weeks), 1
            )
        else:
            weekly_completion_rate = 0.0

        for phase_name in ["Beginner", "Intermediate", "Advanced"]:
            pb = phase_buckets.get(phase_name, {"completed": 0, "remaining": 0})
            total_p = pb["completed"] + pb["remaining"]
            if total_p > 0:
                phase_breakdown.append(
                    {
                        "phase": phase_name,
                        "completed": pb["completed"],
                        "remaining": pb["remaining"],
                        "total": total_p,
                    }
                )

        completed_records.sort(
            key=lambda pair: (pair[0] or pair[1].created_at).replace(tzinfo=None),
            reverse=True,
        )
        for comp_at, t in completed_records[:5]:
            recent_completed.append(
                {
                    "task_id": t.id,
                    "title": t.title,
                    "week_number": t.week_number,
                    "phase": t.phase,
                    "estimated_hours": t.estimated_hours,
                    "completed_at": comp_at.isoformat() if comp_at else None,
                }
            )

    analysis = analyze_skill_gaps(target_career, effective_skill_map, all_careers)
    skills_completed = len(analysis["strong_skills"])
    total_career_skills = len(analysis["all_skills_breakdown"])
    skills_remaining = total_career_skills - skills_completed
    overall_progress_pct = round((tasks_completed / tasks_total) * 100.0, 1) if tasks_total > 0 else 0.0

    return {
        "student_id": student.id,
        "student_name": student.name,
        "target_career_slug": target_career.slug,
        "target_career_title": target_career.title,
        "active_roadmap_id": active_roadmap.id if active_roadmap else None,
        "overall_progress_pct": overall_progress_pct,
        "skills_completed": skills_completed,
        "skills_remaining": skills_remaining,
        "total_career_skills": total_career_skills,
        "weekly_completion_rate": weekly_completion_rate,
        "roadmap_tasks_completed": tasks_completed,
        "roadmap_tasks_total": tasks_total,
        "hours_completed": round(hours_completed, 1),
        "hours_remaining": round(hours_remaining, 1),
        "career_readiness_score": analysis["readiness_score"],
        "readiness_band": analysis["readiness_band"],
        "weekly_progress_series": weekly_series,
        "phase_breakdown": phase_breakdown,
        "skill_status_counts": {
            "Strong": len(analysis["strong_skills"]),
            "Weak": len(analysis["weak_skills"]),
            "Missing": len(analysis["missing_skills"]),
        },
        "recent_completed_tasks": recent_completed,
    }
