"""In-memory PDF resume parser and local NLP skill-extraction engine."""

import io
import re
from typing import Dict, List, Sequence, Tuple
import pdfplumber
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.datasets.career_data import PROFICIENCY_LABELS
from app.models.models import Career, Skill


def extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    """Safely extract text from an in-memory PDF buffer without writing the file to disk."""
    if not pdf_bytes.startswith(b"%PDF"):
        raise ValueError("Invalid PDF signature. Please upload a genuine PDF document.")

    text_chunks: List[str] = []
    try:
        with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
            if len(pdf.pages) == 0:
                raise ValueError("The uploaded PDF contains zero pages.")
            for page in pdf.pages[:15]:  # bound page processing for safety
                extracted = page.extract_text() or ""
                if extracted.strip():
                    text_chunks.append(extracted)
    except ValueError:
        raise
    except Exception as exc:
        raise ValueError(
            "Could not parse this PDF file. Please ensure it is a valid, unencrypted, text-selectable PDF."
        ) from exc

    full_text = "\n".join(text_chunks).strip()[:100_000]
    if not full_text:
        raise ValueError(
            "No extractable text was found in this PDF (it may be a scanned image). "
            "Please export your resume as a text-selectable PDF."
        )
    return full_text


def _estimate_resume_proficiency(text_lower: str, alias: str) -> Tuple[int, str]:
    """Infer conservative proficiency hint from resume context around a detected skill."""
    pattern = rf".{{0,60}}\b{re.escape(alias)}\b.{{0,60}}"
    snippets = re.findall(pattern, text_lower)
    combined = " ".join(snippets)
    if any(word in combined for word in ["built", "architected", "deployed", "production", "designed", "developed"]):
        return 3, "Applied in projects/experience"
    if any(word in combined for word in ["project", "internship", "built", "implemented", "api", "model"]):
        return 2, "Mentioned with project context"
    return 1, "Listed in resume skills/coursework"


def analyze_resume_against_career(
    filename: str,
    pdf_bytes: bytes,
    career: Career,
    all_skills: Sequence[Skill],
) -> Dict[str, object]:
    """Extract skills from resume PDF text using boundary matching + TF-IDF cosine relevance."""
    resume_text = extract_text_from_pdf_bytes(pdf_bytes)
    text_lower = resume_text.lower()

    detected_map: Dict[str, Dict[str, object]] = {}
    for skill in all_skills:
        aliases = [skill.name.lower(), skill.slug.replace("-", " ")] + [
            str(a).lower() for a in (skill.aliases_json or [])
        ]
        # Deduplicate aliases preserving order
        seen_aliases = list(dict.fromkeys(aliases))
        matched_alias = None
        for alias in seen_aliases:
            if len(alias) <= 2:
                # Strict word boundary for very short tokens like 'js', 'py', 'ts', 'ml'
                if re.search(rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])", text_lower):
                    matched_alias = alias
                    break
            else:
                if re.search(rf"(?<![a-z0-9]){re.escape(alias)}(?![a-z0-9])", text_lower):
                    matched_alias = alias
                    break

        if matched_alias:
            inferred_level, evidence = _estimate_resume_proficiency(text_lower, matched_alias)
            detected_map[skill.slug] = {
                "skill_slug": skill.slug,
                "skill_name": skill.name,
                "category": skill.category,
                "matched_term": matched_alias,
                "inferred_level": inferred_level,
                "inferred_level_label": PROFICIENCY_LABELS[inferred_level],
                "evidence_note": evidence,
            }

    detected_career_skills: List[Dict[str, object]] = []
    missing_career_skills: List[Dict[str, object]] = []
    total_weight = 0.0
    matched_weight = 0.0

    for req in sorted(career.skill_requirements, key=lambda r: -r.weight):
        total_weight += req.weight
        if req.skill.slug in detected_map:
            matched_weight += req.weight
            item = {
                **detected_map[req.skill.slug],
                "importance": req.importance,
                "weight": req.weight,
                "is_target_career_skill": True,
            }
            detected_career_skills.append(item)
        else:
            missing_career_skills.append(
                {
                    "skill_slug": req.skill.slug,
                    "skill_name": req.skill.name,
                    "category": req.skill.category,
                    "importance": req.importance,
                    "weight": req.weight,
                    "why_required": req.why_required,
                }
            )

    extra_detected = [
        {**val, "importance": "transferable", "weight": 0, "is_target_career_skill": False}
        for slug, val in detected_map.items()
        if slug not in {item["skill_slug"] for item in detected_career_skills}
    ]

    # Compute local TF-IDF cosine similarity between resume text and target career requirement text
    career_text = " ".join(
        [career.title, career.description]
        + [f"{req.skill.name} {req.why_required}" for req in career.skill_requirements]
    )
    vec = TfidfVectorizer(stop_words="english")
    tfidf = vec.fit_transform([resume_text, career_text])
    text_similarity = round(float(cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]) * 100.0, 1)

    weighted_keyword_match = round((matched_weight / total_weight) * 100.0, 1) if total_weight > 0 else 0.0

    # Actionable resume improvement tips based on actual findings
    improvements: List[str] = []
    if missing_career_skills:
        top_missing = ", ".join(m["skill_name"] for m in missing_career_skills[:4])
        improvements.append(
            f"Missing high-impact {career.title} keywords: {top_missing}. Add them only as you build real projects using them."
        )
    if not re.search(r"\b(\d+%|\d+x|\d+\+|\d+ms|\d+ users)\b", text_lower):
        improvements.append(
            "Add measurable metrics to project bullets (e.g., accuracy %, API latency, test count, or users served)."
        )
    if "github" not in text_lower:
        improvements.append("Include a clickable GitHub profile link with pinned, documented repositories.")
    if len(resume_text) < 500:
        improvements.append(
            "Your resume text appears brief—expand project bullet points to explain problem, tech stack, and result."
        )
    if not improvements:
        improvements.append(
            f"Strong keyword coverage for {career.title}! Tailor your top 2 project bullets to highlight architecture decisions."
        )

    return {
        "filename": filename,
        "file_size_bytes": len(pdf_bytes),
        "extracted_char_count": len(resume_text),
        "target_career_slug": career.slug,
        "target_career_title": career.title,
        "detected_skills": detected_career_skills + extra_detected,
        "missing_skills": missing_career_skills,
        "suggested_improvements": improvements,
        "skill_match_summary": {
            "target_skills_matched": len(detected_career_skills),
            "target_skills_total": len(career.skill_requirements),
            "missing_skills_count": len(missing_career_skills),
            "weighted_skill_coverage_pct": weighted_keyword_match,
            "tfidf_text_similarity_pct": text_similarity,
            "transferable_extra_skills": len(extra_detected),
        },
        "extraction_method": "Local pdfplumber PDF text parser + regex boundary matcher + Scikit-learn TF-IDF similarity (file not persisted)",
    }
