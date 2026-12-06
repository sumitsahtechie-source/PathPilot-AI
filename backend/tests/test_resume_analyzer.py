"""Tests for PDF resume upload validation and skill extraction."""


def test_resume_validation_and_extraction(client):
    # 1. Reject non-PDF file extension
    bad_ext = client.post(
        "/api/resume/analyze",
        files={"file": ("resume.txt", b"Python SQL FastAPI", "text/plain")},
        data={"target_career_slug": "backend-developer"},
    )
    assert bad_ext.status_code == 400

    # 2. Reject fake PDF without %PDF signature
    fake_pdf = client.post(
        "/api/resume/analyze",
        files={"file": ("fake.pdf", b"not a real pdf binary", "application/pdf")},
        data={"target_career_slug": "backend-developer"},
    )
    assert fake_pdf.status_code == 422

    # 3. Reject empty PDF
    empty_pdf = client.post(
        "/api/resume/analyze",
        files={"file": ("empty.pdf", b"", "application/pdf")},
        data={"target_career_slug": "backend-developer"},
    )
    assert empty_pdf.status_code == 400

    # 4. Generate genuine sample PDF via /api/resume/sample-pdf and analyze it
    sample_pdf_res = client.get("/api/resume/sample-pdf")
    assert sample_pdf_res.status_code == 200
    assert sample_pdf_res.content.startswith(b"%PDF")

    analyze_res = client.post(
        "/api/resume/analyze",
        files={"file": ("sample_student_resume.pdf", sample_pdf_res.content, "application/pdf")},
        data={"target_career_slug": "ai-ml-engineer"},
    )
    assert analyze_res.status_code == 200
    data = analyze_res.json()
    detected_slugs = {s["skill_slug"] for s in data["detected_skills"]}
    assert {"python", "sql", "numpy-pandas", "machine-learning", "fastapi-apis"}.issubset(detected_slugs)
    assert data["skill_match_summary"]["target_skills_matched"] >= 5
    assert len(data["missing_skills"]) >= 1

    # 5. Reject oversized PDF (> 5 MB)
    oversized = b"%PDF-1.4\n" + (b"0" * (5 * 1024 * 1024 + 50))
    too_big = client.post(
        "/api/resume/analyze",
        files={"file": ("huge.pdf", oversized, "application/pdf")},
        data={"target_career_slug": "ai-ml-engineer"},
    )
    assert too_big.status_code == 413
