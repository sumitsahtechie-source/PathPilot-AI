"""Tests for the weighted skill-gap algorithm and Scikit-learn career similarities."""


def test_weighted_readiness_calculation_is_exact_and_explainable(client):
    # Analyze with 0 skills -> readiness should be 0.0%
    zero_res = client.post(
        "/api/analyze-skills",
        json={"target_career_slug": "data-analyst", "skills": []},
    )
    assert zero_res.status_code == 200
    zero_data = zero_res.json()
    assert zero_data["readiness_score"] == 0.0
    assert len(zero_data["strong_skills"]) == 0
    assert len(zero_data["missing_skills"]) == len(zero_data["all_skills_breakdown"])

    # Analyze with full target levels -> readiness should be 100.0%
    detail = client.get("/api/careers/data-analyst").json()
    full_skills = [
        {"skill_slug": req["skill_slug"], "proficiency_level": req["target_level"]}
        for req in detail["requirements"]
    ]
    full_res = client.post(
        "/api/analyze-skills",
        json={"target_career_slug": "data-analyst", "skills": full_skills},
    )
    assert full_res.status_code == 200
    full_data = full_res.json()
    assert full_data["readiness_score"] == 100.0
    assert len(full_data["missing_skills"]) == 0
    assert len(full_data["weak_skills"]) == 0
    assert len(full_data["strong_skills"]) == len(detail["requirements"])

    # Partial skills -> verify formula breakdown matches score
    partial_res = client.post(
        "/api/analyze-skills",
        json={
            "target_career_slug": "ai-ml-engineer",
            "skills": [
                {"skill_slug": "python", "proficiency_level": 3},
                {"skill_slug": "numpy-pandas", "proficiency_level": 1},
            ],
        },
    )
    assert partial_res.status_code == 200
    pdata = partial_res.json()
    bd = pdata["calculation_breakdown"]
    expected = round((bd["earned_weight"] / bd["total_weight"]) * 100.0, 1)
    assert pdata["readiness_score"] == expected
    assert len(pdata["career_profile_similarities"]) == 7
    assert any(s["skill_slug"] == "python" for s in pdata["strong_skills"])
    assert any(s["skill_slug"] == "numpy-pandas" for s in pdata["weak_skills"])
