"""Explainable weighted skill-gap analyzer and Scikit-learn career profile similarity scorer."""

from typing import Dict, List, Sequence, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.datasets.career_data import PROFICIENCY_LABELS
from app.models.models import Career, Skill


def readiness_band_label(score: float) -> str:
    if score >= 85:
        return "Interview & Internship Ready"
    if score >= 65:
        return "Strong Foundation — Finalize Projects & Advanced Gaps"
    if score >= 40:
        return "Developing — Focus on Core Skill Gaps"
    return "Early Stage — Start with Foundational Prerequisites"


def compute_career_similarities(
    student_skills_map: Dict[str, int],
    careers: Sequence[Career],
) -> List[Dict[str, object]]:
    """Use Scikit-learn TF-IDF + cosine similarity to compare a student's skill vector against career profiles."""
    if not careers:
        return []

    if not student_skills_map:
        return [
            {
                "career_slug": career.slug,
                "career_title": career.title,
                "similarity_score": 0.0,
            }
            for career in careers
        ]

    # Build weighted token documents (repeat skill slug proportional to level/weight)
    student_tokens: List[str] = []
    for slug, level in student_skills_map.items():
        if level > 0:
            student_tokens.extend([slug.replace("-", "_")] * level)
    student_doc = " ".join(student_tokens) if student_tokens else "none"

    career_docs: List[str] = []
    for career in careers:
        tokens: List[str] = []
        for req in career.skill_requirements:
            repeat = max(1, round(req.weight / 2))
            tokens.extend([req.skill.slug.replace("-", "_")] * repeat)
        career_docs.append(" ".join(tokens))

    vectorizer = TfidfVectorizer(lowercase=True, token_pattern=r"[a-z0-9_]+")
    matrix = vectorizer.fit_transform([student_doc] + career_docs)
    sims = cosine_similarity(matrix[0:1], matrix[1:]).flatten()

    results = [
        {
            "career_slug": career.slug,
            "career_title": career.title,
            "similarity_score": round(float(sim) * 100.0, 1),
        }
        for career, sim in zip(careers, sims)
    ]
    results.sort(key=lambda item: item["similarity_score"], reverse=True)
    return results


def analyze_skill_gaps(
    career: Career,
    student_skills_map: Dict[str, int],
    all_careers: Sequence[Career],
) -> Dict[str, object]:
    """Run explainable weighted skill-gap analysis for a target career."""
    requirements = sorted(
        career.skill_requirements,
        key=lambda req: (-req.weight, req.phase, req.skill.name),
    )

    total_weight = float(sum(req.weight for req in requirements))
    earned_weight = 0.0
    slug_to_name = {req.skill.slug: req.skill.name for req in requirements}

    analyzed_items: List[Dict[str, object]] = []
    strong_skills: List[Dict[str, object]] = []
    weak_skills: List[Dict[str, object]] = []
    missing_skills: List[Dict[str, object]] = []

    for req in requirements:
        skill: Skill = req.skill
        current_level = int(student_skills_map.get(skill.slug, 0))
        current_level = max(0, min(4, current_level))
        target_level = int(req.target_level)

        fulfillment_ratio = min(current_level / float(target_level), 1.0) if target_level > 0 else 1.0
        weighted_earned = round(req.weight * fulfillment_ratio, 2)
        weighted_max = float(req.weight)
        earned_weight += weighted_earned

        gap_levels = max(0, target_level - current_level)
        prereqs: List[str] = list(skill.prerequisites_json or [])
        prereqs_met = all(student_skills_map.get(p, 0) >= 1 for p in prereqs)

        if current_level >= target_level:
            status = "Strong"
            priority_score = 0.0
            priority_label = "Completed"
            why_recommended = (
                f"Target met ({PROFICIENCY_LABELS[current_level]} >= {PROFICIENCY_LABELS[target_level]}). "
                f"{req.why_required}"
            )
            next_action = f"Apply {skill.name} in a portfolio project or timed practice challenge to keep it sharp."
        elif current_level > 0:
            status = "Weak"
            priority_score = round(
                req.weight * (gap_levels / float(target_level)) * (1.25 if prereqs_met else 0.8),
                2,
            )
            priority_label = "High" if (req.importance == "core" or priority_score >= 5.0) else "Medium"
            why_recommended = (
                f"Currently at {PROFICIENCY_LABELS[current_level]} but {career.title} requires "
                f"{PROFICIENCY_LABELS[target_level]} (weight {req.weight}/10). {req.why_required}"
            )
            next_action = (
                f"Bridge the {gap_levels}-level gap in {skill.name} with focused intermediate exercises and a mini-project."
            )
        else:
            status = "Missing"
            priority_score = round(
                req.weight * (1.3 if prereqs_met else 0.75),
                2,
            )
            if req.importance == "core" or priority_score >= 7.0:
                priority_label = "High"
            elif priority_score >= 4.0:
                priority_label = "Medium"
            else:
                priority_label = "Low"

            prereq_names = [slug_to_name.get(p, p.replace("-", " ").title()) for p in prereqs]
            prereq_note = (
                "All prerequisites satisfied."
                if prereqs_met
                else f"Start after covering prerequisites: {', '.join(prereq_names)}."
            )
            why_recommended = (
                f"Missing required {req.importance} skill (weight {req.weight}/10). "
                f"{req.why_required} {prereq_note}"
            )
            next_action = (
                f"Begin {skill.name} at the Beginner level (~{round(skill.base_learning_hours * (target_level / 3.0), 1)} est. hrs) "
                + (f"once {', '.join(prereq_names)} basics are covered." if not prereqs_met else "this week.")
            )

        estimated_remaining_hours = round(
            skill.base_learning_hours * (gap_levels / float(max(target_level, 1))) * (target_level / 2.5),
            1,
        )
        if gap_levels > 0 and estimated_remaining_hours < 4.0:
            estimated_remaining_hours = 4.0

        readiness_gain_pct = (
            round(((weighted_max - weighted_earned) / total_weight) * 100.0, 1)
            if total_weight > 0 and gap_levels > 0
            else 0.0
        )

        item = {
            "skill_id": skill.id,
            "skill_slug": skill.slug,
            "skill_name": skill.name,
            "category": skill.category,
            "importance": req.importance,
            "weight": req.weight,
            "current_level": current_level,
            "current_level_label": PROFICIENCY_LABELS[current_level],
            "target_level": target_level,
            "target_level_label": PROFICIENCY_LABELS[target_level],
            "gap_levels": gap_levels,
            "fulfillment_ratio": round(fulfillment_ratio, 3),
            "weighted_earned": weighted_earned,
            "weighted_max": weighted_max,
            "status": status,
            "priority_score": priority_score,
            "priority_label": priority_label,
            "phase": req.phase,
            "prerequisites": prereqs,
            "prerequisites_met": prereqs_met,
            "why_recommended": why_recommended,
            "next_action": next_action,
            "estimated_remaining_hours": estimated_remaining_hours if gap_levels > 0 else 0.0,
            "readiness_gain_pct": readiness_gain_pct,
        }
        analyzed_items.append(item)

        if status == "Strong":
            strong_skills.append(item)
        elif status == "Weak":
            weak_skills.append(item)
        else:
            missing_skills.append(item)

    readiness_score = round((earned_weight / total_weight) * 100.0, 1) if total_weight > 0 else 0.0

    # Recommended next skills: uncompleted skills ranked by prerequisites met first, then priority_score
    recommended_next = sorted(
        [item for item in analyzed_items if item["gap_levels"] > 0],
        key=lambda x: (not x["prerequisites_met"], -x["priority_score"], -x["weight"]),
    )

    similarities = compute_career_similarities(student_skills_map, all_careers)

    return {
        "career_id": career.id,
        "career_slug": career.slug,
        "career_title": career.title,
        "readiness_score": readiness_score,
        "readiness_band": readiness_band_label(readiness_score),
        "calculation_breakdown": {
            "formula": "Readiness (%) = (Sum(skill_weight * min(current_level / target_level, 1.0)) / Sum(skill_weight)) * 100",
            "total_weight": round(total_weight, 2),
            "earned_weight": round(earned_weight, 2),
            "readiness_percentage": readiness_score,
            "strong_count": len(strong_skills),
            "weak_count": len(weak_skills),
            "missing_count": len(missing_skills),
            "similarity_note": (
                "Career profile similarity uses local Scikit-learn TF-IDF cosine similarity on skill tokens "
                "to complement the transparent weighted readiness formula."
            ),
        },
        "strong_skills": strong_skills,
        "existing_developing_skills": weak_skills,
        "weak_skills": weak_skills,
        "missing_skills": missing_skills,
        "recommended_next_skills": recommended_next[:5],
        "all_skills_breakdown": analyzed_items,
        "career_profile_similarities": similarities,
    }
