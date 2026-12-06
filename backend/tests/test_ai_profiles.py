"""Phase 2 AI Quality tests across 5 distinct student profiles, career paths, and schedule variations."""

import pytest


PROFILES = [
    {
        "name": "Profile 1: 1st-Year Beginner",
        "academic_year": "1st Year",
        "target_career_slug": "software-engineer",
        "daily_hours": 1.0,
        "learning_style": "structured",
        "timeline_weeks": 16,
        "skills": [],
        "expected_min_readiness": 0.0,
        "expected_max_readiness": 0.0,
        "prereq_pairs": [("python", "dsa"), ("sql", "system-design")],
    },
    {
        "name": "Profile 2: 2nd-Year Frontend Starter",
        "academic_year": "2nd Year",
        "target_career_slug": "full-stack-developer",
        "daily_hours": 2.0,
        "learning_style": "visual",
        "timeline_weeks": 12,
        "skills": [
            {"skill_slug": "html-css-tailwind", "proficiency_level": 3},
            {"skill_slug": "javascript-ts", "proficiency_level": 2},
            {"skill_slug": "git-github", "proficiency_level": 2},
        ],
        "expected_min_readiness": 30.0,
        "expected_max_readiness": 55.0,
        "prereq_pairs": [("html-css-tailwind", "javascript-ts"), ("javascript-ts", "react-frontend")],
    },
    {
        "name": "Profile 3: 3rd-Year Data Science Learner",
        "academic_year": "3rd Year",
        "target_career_slug": "data-scientist",
        "daily_hours": 2.5,
        "learning_style": "reading",
        "timeline_weeks": 10,
        "skills": [
            {"skill_slug": "python", "proficiency_level": 3},
            {"skill_slug": "statistics-probability", "proficiency_level": 2},
            {"skill_slug": "sql", "proficiency_level": 2},
        ],
        "expected_min_readiness": 30.0,
        "expected_max_readiness": 60.0,
        "prereq_pairs": [("python", "numpy-pandas"), ("numpy-pandas", "machine-learning")],
    },
    {
        "name": "Profile 4: 3rd-Year Business/Data Analyst",
        "academic_year": "3rd Year",
        "target_career_slug": "data-analyst",
        "daily_hours": 2.0,
        "learning_style": "hands-on",
        "timeline_weeks": 8,
        "skills": [
            {"skill_slug": "sql", "proficiency_level": 3},
            {"skill_slug": "excel-bi", "proficiency_level": 3},
            {"skill_slug": "data-visualization", "proficiency_level": 2},
        ],
        "expected_min_readiness": 40.0,
        "expected_max_readiness": 70.0,
        "prereq_pairs": [("python", "numpy-pandas")],
    },
    {
        "name": "Profile 5: 4th-Year Advanced Backend Builder",
        "academic_year": "4th Year",
        "target_career_slug": "backend-developer",
        "daily_hours": 3.0,
        "learning_style": "hands-on",
        "timeline_weeks": 12,
        "skills": [
            {"skill_slug": "python", "proficiency_level": 3},
            {"skill_slug": "sql", "proficiency_level": 3},
            {"skill_slug": "git-github", "proficiency_level": 3},
            {"skill_slug": "fastapi-apis", "proficiency_level": 3},
            {"skill_slug": "testing-qa", "proficiency_level": 2},
            {"skill_slug": "docker", "proficiency_level": 2},
        ],
        "expected_min_readiness": 60.0,
        "expected_max_readiness": 75.0,
        "prereq_pairs": [("sql", "system-design"), ("fastapi-apis", "auth-security")],
    },
]


@pytest.mark.parametrize("profile", PROFILES, ids=[p["name"] for p in PROFILES])
def test_five_diverse_student_profiles(client, profile):
    created = client.post(
        "/api/students",
        json={
            "name": profile["name"],
            "degree": "B.Tech",
            "branch": "CSE",
            "academic_year": profile["academic_year"],
            "target_career_slug": profile["target_career_slug"],
            "daily_hours": profile["daily_hours"],
            "learning_style": profile["learning_style"],
            "timeline_weeks": profile["timeline_weeks"],
            "skills": profile["skills"],
        },
    )
    assert created.status_code == 201
    sid = created.json()["id"]

    # 1. Skill gap analysis bounds & explainability
    gap = client.post(
        "/api/analyze-skills",
        json={"student_id": sid, "target_career_slug": profile["target_career_slug"]},
    ).json()
    score = gap["readiness_score"]
    assert profile["expected_min_readiness"] <= score <= profile["expected_max_readiness"]

    # Verify sum of readiness_gain_pct across gap skills matches 100 - readiness_score (within rounding)
    total_gain = sum(item["readiness_gain_pct"] for item in gap["all_skills_breakdown"])
    assert abs((score + total_gain) - 100.0) <= 1.0

    # Verify prerequisite human-readable names & non-empty explanations
    for item in gap["all_skills_breakdown"]:
        assert item["why_recommended"]
        assert item["next_action"]

    # 2. Roadmap topological ordering & daily hour adaptation
    rm = client.post("/api/roadmaps/generate", json={"student_id": sid}).json()
    assert rm["pace_note"]
    seq_slugs = [s["skill_slug"] for s in rm["learning_sequence"]]
    for before_slug, after_slug in profile["prereq_pairs"]:
        assert seq_slugs.index(before_slug) < seq_slugs.index(after_slug)

    # Every individual task should remain realistically bounded relative to daily_hours
    all_tasks = [t for w in rm["weekly_milestones"] for t in w["tasks"]]
    max_task_hours = max(t["estimated_hours"] for t in all_tasks)
    assert max_task_hours <= max(profile["daily_hours"] * 3.0, 3.0)


def test_cross_career_differentiation_and_schedule_adaptation(client):
    # Web starter should have higher readiness on Full Stack Developer than AI/ML Engineer
    web_skills = [
        {"skill_slug": "html-css-tailwind", "proficiency_level": 3},
        {"skill_slug": "javascript-ts", "proficiency_level": 3},
        {"skill_slug": "react-frontend", "proficiency_level": 2},
    ]
    fs_gap = client.post(
        "/api/analyze-skills",
        json={"target_career_slug": "full-stack-developer", "skills": web_skills},
    ).json()
    ai_gap = client.post(
        "/api/analyze-skills",
        json={"target_career_slug": "ai-ml-engineer", "skills": web_skills},
    ).json()
    assert fs_gap["readiness_score"] > ai_gap["readiness_score"] + 25.0

    # Schedule adaptation: 1.0 hr/day vs 5.0 hrs/day for the same student
    st = client.post(
        "/api/students",
        json={
            "name": "Schedule Compare Student",
            "degree": "B.Tech",
            "branch": "CSE",
            "academic_year": "2nd Year",
            "target_career_slug": "ai-ml-engineer",
            "daily_hours": 1.0,
            "learning_style": "hands-on",
            "timeline_weeks": 16,
            "skills": [{"skill_slug": "python", "proficiency_level": 1}],
        },
    ).json()

    rm_slow = client.post(
        "/api/roadmaps/generate",
        json={"student_id": st["id"], "daily_hours": 1.0, "timeline_weeks": 16},
    ).json()
    rm_fast = client.post(
        "/api/roadmaps/generate",
        json={"student_id": st["id"], "daily_hours": 5.0, "timeline_weeks": 16},
    ).json()

    assert rm_slow["total_weeks"] > rm_fast["total_weeks"]
    slow_tasks = [t for w in rm_slow["weekly_milestones"] for t in w["tasks"]]
    fast_tasks = [t for w in rm_fast["weekly_milestones"] for t in w["tasks"]]
    assert max(t["estimated_hours"] for t in slow_tasks) <= 3.0
    assert rm_slow["daily_hours"] == 1.0
    assert rm_fast["daily_hours"] == 5.0
    assert "Comfortable pace" in rm_fast["pace_note"]
