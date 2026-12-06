"""Tests for dependency-aware roadmap generation, progress persistence, and dashboard sync."""


def test_roadmap_dependency_order_and_progress_persistence(client):
    # Create student with only Python at Beginner
    student_res = client.post(
        "/api/students",
        json={
            "name": "Priya Nair",
            "degree": "B.Tech",
            "branch": "CSE",
            "academic_year": "2nd Year",
            "target_career_slug": "ai-ml-engineer",
            "daily_hours": 2.0,
            "learning_style": "structured",
            "timeline_weeks": 10,
            "skills": [{"skill_slug": "python", "proficiency_level": 1}],
        },
    )
    assert student_res.status_code == 201
    student_id = student_res.json()["id"]

    roadmap_res = client.post(
        "/api/roadmaps/generate",
        json={"student_id": student_id},
    )
    assert roadmap_res.status_code == 201
    roadmap = roadmap_res.json()
    assert roadmap["total_tasks"] > 5
    assert roadmap["completion_percentage"] == 0.0

    # Check prerequisite topological ordering in learning_sequence:
    # python must appear before machine-learning, and machine-learning before deep-learning
    seq_slugs = [item["skill_slug"] for item in roadmap["learning_sequence"]]
    assert seq_slugs.index("python") < seq_slugs.index("machine-learning")
    assert seq_slugs.index("machine-learning") < seq_slugs.index("deep-learning")

    # Mark first task completed and verify persistence in GET /roadmaps/{id} and GET /dashboard/{student_id}
    first_task = roadmap["weekly_milestones"][0]["tasks"][0]
    prog_res = client.post(
        "/api/progress",
        json={
            "student_id": student_id,
            "roadmap_id": roadmap["id"],
            "task_id": first_task["id"],
            "completed": True,
            "notes": "Finished initial exercises",
        },
    )
    assert prog_res.status_code == 200
    assert prog_res.json()["completed"] is True
    assert prog_res.json()["completed_tasks"] == 1

    fetched_roadmap = client.get(f"/api/roadmaps/{roadmap['id']}").json()
    assert fetched_roadmap["completed_tasks"] == 1
    assert fetched_roadmap["weekly_milestones"][0]["tasks"][0]["completed"] is True

    dash = client.get(f"/api/dashboard/{student_id}").json()
    assert dash["roadmap_tasks_completed"] == 1
    assert dash["roadmap_tasks_total"] == roadmap["total_tasks"]
    assert dash["overall_progress_pct"] > 0
    assert dash["hours_completed"] == first_task["estimated_hours"]

    # Adaptive scheduling: generating with higher daily_hours should fit into fewer or equal weeks
    rm_fast = client.post(
        "/api/roadmaps/generate",
        json={"student_id": student_id, "daily_hours": 5.0, "timeline_weeks": 6},
    )
    assert rm_fast.status_code == 201
    assert rm_fast.json()["daily_hours"] == 5.0
    assert rm_fast.json()["total_weeks"] <= 6

    # Invalid student / roadmap should return 404
    assert client.get("/api/students/99999").status_code == 404
    assert client.get("/api/roadmaps/99999").status_code == 404
