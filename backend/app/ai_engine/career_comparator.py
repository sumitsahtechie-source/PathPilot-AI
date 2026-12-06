"""Side-by-side career comparison and transparent learning effort estimation."""

from typing import Dict, List, Sequence

from app.ai_engine.analyzer import analyze_skill_gaps
from app.models.models import Career


EFFORT_DISCLAIMER = (
    "Estimate only — calculated from base skill learning hours, remaining proficiency gaps, "
    "and your daily study hours. Actual duration varies with prior coding familiarity and project depth."
)


def compare_two_careers(
    career_a: Career,
    career_b: Career,
    student_skills_map: Dict[str, int],
    all_careers: Sequence[Career],
    daily_hours: float,
) -> Dict[str, object]:
    """Compare two career paths on skill overlap, student readiness, gaps, and estimated effort."""
    analysis_a = analyze_skill_gaps(career_a, student_skills_map, all_careers)
    analysis_b = analyze_skill_gaps(career_b, student_skills_map, all_careers)

    def _build_column(career: Career, analysis: Dict[str, object]) -> Dict[str, object]:
        gap_items = list(analysis["weak_skills"]) + list(analysis["missing_skills"])
        est_hours = round(sum(float(item["estimated_remaining_hours"]) for item in gap_items), 1)
        weekly_hours = max(daily_hours * 6.0, 1.0)
        est_weeks = round(est_hours / weekly_hours, 1)
        top_missing = [
            str(item["skill_name"])
            for item in sorted(gap_items, key=lambda x: -float(x["priority_score"]))[:4]
        ]

        return {
            "career_slug": career.slug,
            "career_title": career.title,
            "tagline": career.tagline,
            "required_skill_count": len(analysis["all_skills_breakdown"]),
            "strong_skills_count": len(analysis["strong_skills"]),
            "gap_skills_count": len(gap_items),
            "current_readiness_score": analysis["readiness_score"],
            "estimated_learning_hours": est_hours,
            "estimated_weeks_at_daily_hours": est_weeks,
            "effort_disclaimer": EFFORT_DISCLAIMER,
            "top_missing_skills": top_missing,
            "suggested_projects": list(career.suggested_projects_json or []),
        }

    col_a = _build_column(career_a, analysis_a)
    col_b = _build_column(career_b, analysis_b)

    skills_a = {req.skill.name for req in career_a.skill_requirements}
    skills_b = {req.skill.name for req in career_b.skill_requirements}
    shared = sorted(skills_a & skills_b)
    only_a = sorted(skills_a - skills_b)
    only_b = sorted(skills_b - skills_a)

    if col_a["current_readiness_score"] > col_b["current_readiness_score"] + 5:
        rec_note = (
            f"Based on your current skills, you are closer to {career_a.title} "
            f"({col_a['current_readiness_score']}% vs {col_b['current_readiness_score']}% readiness) "
            f"and require ~{col_a['estimated_learning_hours']} estimated hours."
        )
    elif col_b["current_readiness_score"] > col_a["current_readiness_score"] + 5:
        rec_note = (
            f"Based on your current skills, you are closer to {career_b.title} "
            f"({col_b['current_readiness_score']}% vs {col_a['current_readiness_score']}% readiness) "
            f"and require ~{col_b['estimated_learning_hours']} estimated hours."
        )
    else:
        rec_note = (
            f"Both paths share {len(shared)} overlapping skills ({', '.join(shared[:4])}). "
            f"Choose based on whether you prefer {career_a.title}'s focus ({', '.join(only_a[:2]) or 'core stack'}) "
            f"or {career_b.title}'s focus ({', '.join(only_b[:2]) or 'core stack'})."
        )

    return {
        "career_a": col_a,
        "career_b": col_b,
        "shared_skills": shared,
        "unique_to_a": only_a,
        "unique_to_b": only_b,
        "recommendation_note": rec_note,
    }
