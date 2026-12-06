"""Dependency-aware topological sorting and adaptive weekly/daily roadmap generator."""

import heapq
import math
from typing import Dict, List, Tuple

from app.datasets.career_data import PROFICIENCY_LABELS
from app.models.models import Career, Student


PHASE_ORDER = {"Beginner": 0, "Intermediate": 1, "Advanced": 2}


def _topological_skill_order(analyzed_items: List[Dict[str, object]]) -> List[Dict[str, object]]:
    """Order skills respecting prerequisites using Kahn's algorithm with a priority min-heap."""
    by_slug: Dict[str, Dict[str, object]] = {item["skill_slug"]: item for item in analyzed_items}
    in_degree: Dict[str, int] = {slug: 0 for slug in by_slug}
    dependents: Dict[str, List[str]] = {slug: [] for slug in by_slug}

    for slug, item in by_slug.items():
        for prereq in item["prerequisites"]:
            if prereq in by_slug:
                in_degree[slug] += 1
                dependents[prereq].append(slug)

    heap: List[Tuple[int, int, str]] = []
    for slug, deg in in_degree.items():
        if deg == 0:
            item = by_slug[slug]
            heapq.heappush(
                heap,
                (PHASE_ORDER.get(str(item["phase"]), 1), -int(item["weight"]), slug),
            )

    ordered: List[Dict[str, object]] = []
    visited = set()

    while heap:
        _, _, slug = heapq.heappop(heap)
        if slug in visited:
            continue
        visited.add(slug)
        ordered.append(by_slug[slug])
        for dep in dependents[slug]:
            in_degree[dep] -= 1
            if in_degree[dep] <= 0 and dep not in visited:
                dep_item = by_slug[dep]
                heapq.heappush(
                    heap,
                    (PHASE_ORDER.get(str(dep_item["phase"]), 1), -int(dep_item["weight"]), dep),
                )

    # Fallback in case of any unexpected cycle in dataset
    for item in analyzed_items:
        if item["skill_slug"] not in visited:
            ordered.append(item)

    return ordered


def _style_activity_prefix(learning_style: str) -> str:
    prefixes = {
        "hands-on": "Code-first lab & mini-build",
        "visual": "Visual architecture walkthrough & diagramming",
        "reading": "Official docs deep-dive & structured notes",
        "structured": "Guided module study & checkpoint quiz",
    }
    return prefixes.get(learning_style, "Focused practice session")


def generate_adaptive_roadmap_plan(
    student: Student,
    career: Career,
    analysis: Dict[str, object],
    daily_hours: float,
    timeline_weeks: int,
    learning_style: str,
) -> Dict[str, object]:
    """Build an adaptive Beginner -> Intermediate -> Advanced roadmap with weekly/daily tasks."""
    ordered_skills = _topological_skill_order(list(analysis["all_skills_breakdown"]))
    weekly_capacity_hours = round(daily_hours * 6.0, 1)  # 6 study days/week + 1 rest/buffer day
    total_available_hours = round(weekly_capacity_hours * timeline_weeks, 1)

    learning_sequence = []
    raw_tasks: List[Dict[str, object]] = []
    style_prefix = _style_activity_prefix(learning_style)

    # Build skill tasks proportional to remaining skill gaps
    skills_with_gaps = [s for s in ordered_skills if int(s["gap_levels"]) > 0]
    strong_skills = [s for s in ordered_skills if int(s["gap_levels"]) == 0]

    for idx, item in enumerate(ordered_skills, start=1):
        learning_sequence.append(
            {
                "order": idx,
                "skill_id": item["skill_id"],
                "skill_slug": item["skill_slug"],
                "skill_name": item["skill_name"],
                "phase": item["phase"],
                "status": item["status"],
                "current_level": item["current_level_label"],
                "target_level": item["target_level_label"],
                "estimated_hours": item["estimated_remaining_hours"],
                "prerequisites": item["prerequisites"],
                "why_recommended": item["why_recommended"],
            }
        )

    # Determine scale factor if timeline capacity is tighter/looser than raw gap hours
    raw_total_hours = sum(float(s["estimated_remaining_hours"]) for s in skills_with_gaps)
    if not skills_with_gaps:
        raw_total_hours = 12.0  # Capstone & interview refinement tasks

    project_reserve_hours = min(18.0, round(total_available_hours * 0.2, 1))
    study_budget = max(8.0, total_available_hours - project_reserve_hours)
    scale = min(1.3, max(0.45, study_budget / raw_total_hours)) if raw_total_hours > 0 else 1.0

    for item in skills_with_gaps:
        skill_hours = max(2.0, round(float(item["estimated_remaining_hours"]) * scale, 1))
        priority = str(item["priority_label"])
        if priority == "Completed":
            priority = "Low"
        phase = str(item["phase"])
        skill_id = int(item["skill_id"])
        skill_name = str(item["skill_name"])

        # Split each skill into 2 to 4 concrete tasks (Concept -> Practice -> Applied Mini-Build)
        if skill_hours <= 4.0:
            splits = [
                (
                    "Concept",
                    f"{skill_name}: Core Foundations",
                    f"{style_prefix}: cover key concepts from {item['current_level_label']} toward {item['target_level_label']}. {item['why_recommended']}",
                    f"Complete 3 guided exercises applying {skill_name} basics without copy-pasting.",
                    skill_hours,
                )
            ]
        elif skill_hours <= 10.0:
            h1 = round(skill_hours * 0.45, 1)
            h2 = round(skill_hours - h1, 1)
            splits = [
                (
                    "Concept",
                    f"{skill_name}: Core Concepts & Mental Model",
                    f"{style_prefix} focusing on {skill_name} fundamentals and common pitfalls.",
                    f"Summarize core patterns in your notes and run 5 small code/query experiments.",
                    h1,
                ),
                (
                    "Practice",
                    f"{skill_name}: Applied Practice & Debugging",
                    f"Bridge gap from {item['current_level_label']} to {item['target_level_label']} with targeted problem sets.",
                    f"Build a small standalone script or notebook module demonstrating {skill_name}.",
                    h2,
                ),
            ]
        else:
            h1 = round(skill_hours * 0.35, 1)
            h2 = round(skill_hours * 0.35, 1)
            h3 = round(skill_hours - h1 - h2, 1)
            splits = [
                (
                    "Concept",
                    f"{skill_name}: Structured Foundations",
                    f"{style_prefix}: learn {skill_name} building blocks ({item['why_recommended']}).",
                    f"Work through the Beginner resource examples and annotate every step.",
                    h1,
                ),
                (
                    "Practice",
                    f"{skill_name}: Intermediate Problem Solving",
                    f"Deepen fluency in {skill_name} toward {item['target_level_label']} proficiency.",
                    f"Solve 5-8 intermediate exercises and write assertions or validation checks.",
                    h2,
                ),
                (
                    "Project",
                    f"{skill_name}: Mini-Project Milestone",
                    f"Synthesize {skill_name} in a realistic mini-deliverable for your GitHub portfolio.",
                    f"Push a clean repository module with README instructions and sample output.",
                    h3,
                ),
            ]

        for task_type, title, description, exercise, hours in splits:
            raw_tasks.append(
                {
                    "skill_id": skill_id,
                    "phase": phase,
                    "title": title,
                    "description": description,
                    "task_type": task_type,
                    "practice_exercise": exercise,
                    "estimated_hours": max(1.0, round(hours, 1)),
                    "priority": priority,
                }
            )

    # Add refresher for strong skills if student already meets all/most requirements
    if strong_skills and len(raw_tasks) < timeline_weeks:
        for strong in strong_skills[:2]:
            raw_tasks.append(
                {
                    "skill_id": int(strong["skill_id"]),
                    "phase": str(strong["phase"]),
                    "title": f"{strong['skill_name']}: Interview & Edge-Case Refresher",
                    "description": f"You already meet the {strong['target_level_label']} target. Practice explaining trade-offs clearly.",
                    "task_type": "Review",
                    "practice_exercise": f"Complete 2 timed intermediate challenges in {strong['skill_name']}.",
                    "estimated_hours": max(1.5, min(3.0, daily_hours)),
                    "priority": "Low",
                }
            )

    # Add career suggested projects at the Advanced/Capstone stage
    for proj in list(career.suggested_projects_json or [])[:2]:
        raw_tasks.append(
            {
                "skill_id": None,
                "phase": "Advanced",
                "title": f"Portfolio Project: {proj['title']}",
                "description": f"{proj['description']} (Skills: {', '.join(proj['skills'])})",
                "task_type": "Project",
                "practice_exercise": "Implement end-to-end, add tests, document architecture in README.md, and push to GitHub.",
                "estimated_hours": max(3.0, round(min(8.0, daily_hours * 3.0), 1)),
                "priority": "High",
            }
        )

    # Pack tasks into weeks & days (1..6) adapting to daily_hours and timeline_weeks
    max_week_hours = max(daily_hours * 6.0, 2.0)
    current_week = 1
    current_day = 1
    day_hours_used = 0.0
    week_hours_used = 0.0

    scheduled_tasks: List[Dict[str, object]] = []
    for idx, task in enumerate(raw_tasks, start=1):
        est = float(task["estimated_hours"])
        # Split oversized single tasks into realistic daily chunks scaled to daily_hours
        session_cap = max(daily_hours * 1.25, 1.5)
        if est > session_cap and est > 2.5:
            chunks = min(6, max(2, math.ceil(est / session_cap)))
            chunk_hours = max(1.0, round(est / chunks, 1))
            sub_items = [
                {**task, "title": f"{task['title']} (Part {p}/{chunks})", "estimated_hours": chunk_hours}
                for p in range(1, chunks + 1)
            ]
        else:
            sub_items = [task]

        for sub in sub_items:
            h = float(sub["estimated_hours"])
            if week_hours_used + h > max_week_hours and current_week < timeline_weeks:
                current_week += 1
                current_day = 1
                day_hours_used = 0.0
                week_hours_used = 0.0
            elif day_hours_used + h > max(daily_hours, 1.5):
                if current_day < 6:
                    current_day += 1
                    day_hours_used = 0.0
                elif current_week < timeline_weeks:
                    current_week += 1
                    current_day = 1
                    day_hours_used = 0.0
                    week_hours_used = 0.0

            scheduled_tasks.append(
                {
                    **sub,
                    "week_number": min(current_week, timeline_weeks),
                    "day_number": current_day,
                    "order_index": len(scheduled_tasks) + 1,
                }
            )
            day_hours_used += h
            week_hours_used += h

    total_estimated_hours = round(sum(float(t["estimated_hours"]) for t in scheduled_tasks), 1)
    active_weeks = max([int(t["week_number"]) for t in scheduled_tasks] or [1])

    if total_estimated_hours > total_available_hours * 1.05:
        pace_note = (
            f"Compressed pace: ~{total_estimated_hours} est. hrs vs. {total_available_hours} hrs available "
            f"across {timeline_weeks} weeks ({daily_hours} hrs/day). Focus on High-priority core skills first or extend your timeline."
        )
    elif active_weeks < timeline_weeks:
        buffer_weeks = timeline_weeks - active_weeks
        pace_note = (
            f"Comfortable pace: at {daily_hours} hrs/day, scheduled modules complete in {active_weeks} weeks, "
            f"leaving {buffer_weeks} buffer week(s) for capstone refinement, DSA practice, and mock interviews."
        )
    else:
        pace_note = (
            f"Balanced pace: ~{total_estimated_hours} est. hrs fit cleanly into {active_weeks} weeks "
            f"at {daily_hours} hrs/day (6 study days + 1 review/rest day per week)."
        )

    phase_summaries = []
    for phase_name in ["Beginner", "Intermediate", "Advanced"]:
        p_tasks = [t for t in scheduled_tasks if t["phase"] == phase_name]
        if p_tasks:
            phase_summaries.append(
                {
                    "phase": phase_name,
                    "task_count": len(p_tasks),
                    "estimated_hours": round(sum(float(t["estimated_hours"]) for t in p_tasks), 1),
                    "weeks": sorted(list({int(t["week_number"]) for t in p_tasks})),
                }
            )

    return {
        "title": f"{career.title} Personalized Roadmap ({timeline_weeks} Weeks)",
        "total_weeks": active_weeks,
        "daily_hours": daily_hours,
        "total_estimated_hours": total_estimated_hours,
        "readiness_at_generation": analysis["readiness_score"],
        "learning_sequence": learning_sequence,
        "phase_summaries": phase_summaries,
        "recommended_projects": list(career.suggested_projects_json or []),
        "pace_note": pace_note,
        "tasks": scheduled_tasks,
    }
