# Hackathon Submission Guide — Cosmo Hacks 2026

- **Project Name:** PathPilot AI
- **Tagline:** From Your Current Skills to Your Dream Career.
- **Event:** Cosmo Hacks 2026
- **Theme:** Tech for Student & Community Life
- **Key Differentiator:** PathPilot AI does not just tell students what career to choose. It shows them exactly what skills they are missing, why each skill matters, what to learn next in prerequisite order, and how to measure their real progress.

---

## 3-Minute Live Judge Demo Script

1. **0:00–0:25 — Problem & Overview (`/`)**:
   - Frame the college student problem: scattered tutorials, unclear internship bars, and learning advanced frameworks before prerequisites.
   - Click **Start Your Assessment** (or **Explore Sample Demo Flow** for instant seeded data).
2. **0:25–0:55 — Student Assessment (`/assessment`)**:
   - Enter profile (`B.Tech`, `CSE`, `3rd Year`, `AI/ML Engineer`, `2.5 hrs/day`, `12 weeks`), pick current skills (`Python: Intermediate`, `Git & GitHub: Beginner`), and submit.
3. **0:55–1:30 — Explainable Skill Gap Analyzer (`/skill-gap`)**:
   - Show the exact transparent formula (`Earned Weight / Total Weight`), Strong/Weak/Missing tabs, `+X% gain` impact badges, "Why it matters" explanations, and Recharts gap chart.
4. **1:30–2:00 — Dependency-Aware Roadmap & Weekly Planner (`/roadmap` → `/planner`)**:
   - Highlight prerequisite ordering (`Python` → `NumPy & Pandas` → `Machine Learning` → `Deep Learning`), schedule adaptation note, portfolio projects, and mark a task complete in Weekly Planner.
5. **2:00–2:30 — Live Progress Dashboard (`/dashboard`)**:
   - Show real metrics and Recharts visualizations updating immediately from SQLite.
6. **2:30–3:00 — Resume Analyzer, Internship Readiness & Career Compare (`/resume`, `/internship-readiness`, `/compare`)**:
   - Click **Test With Sample Student Resume PDF** to show privacy-first in-memory PDF extraction, toggle an Internship Readiness item, and compare `AI/ML Engineer` vs `Backend Developer`.

---

## Pre-Submission Checklist

- [x] **Codebase**: Modular separation (`api/`, `ai_engine/`, `services/`, `models/`, `schemas/`, `datasets/`, `tests/`, `frontend/`)
- [x] **No Paid AI Keys**: Works 100% locally offline (no API keys required)
- [x] **Persistence**: SQLite database auto-initializes, seeds sample data, and persists progress across restarts
- [x] **Automated Tests**: `pytest -v` passing (13 tests across 5 student profiles, API endpoints, roadmap ordering, progress persistence, and PDF validation)
- [x] **Frontend Build**: `npm run build` succeeds cleanly with zero errors
- [x] **Documentation**: README, Architecture Mermaid Diagram, DB Schema, API Docs, AI Algorithm Docs, and Demo Script ready
- [ ] **GitHub / Devpost**: Do not push or submit until final user approval
