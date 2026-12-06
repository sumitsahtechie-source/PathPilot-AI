# PathPilot AI

> **From Your Current Skills to Your Dream Career.**  
> Built for **Cosmo Hacks 2026** — *Theme: Tech for Student & Community Life*

PathPilot AI is an explainable career-navigation platform for college students. Instead of giving vague career advice, it analyzes a student's current skills, academic stage, and weekly study availability to show **exactly which skills are missing**, **why each skill is required**, **what to learn next in prerequisite order**, and **how to measure real progress** toward internship readiness.

---

## Core Differentiator

> *"PathPilot AI does not just tell students what career to choose. It shows them exactly what skills they are missing, what to learn next, and how to measure their progress."*

---

## Architecture Overview

```mermaid
flowchart LR
    UI["React + Vite + Tailwind UI<br/>(Recharts, Lucide Icons)"] -->|"/api/* (Vite Proxy)"| API["FastAPI REST API<br/>(Pydantic v2 Validation)"]
    API --> SVC["Service Layer<br/>(Student, Career, Roadmap, Dashboard)"]
    SVC --> AI["Local AI & NLP Engine<br/>• Weighted Skill-Gap Analyzer<br/>• Scikit-learn TF-IDF Similarity<br/>• Kahn Topological Roadmap Planner<br/>• pdfplumber In-Memory Resume Parser"]
    SVC --> ORM["SQLAlchemy 2.x ORM"]
    ORM --> DB[("SQLite Database<br/>pathpilot.db")]
```

---

## Key Features

- **Student Assessment (`/assessment`)**: Captures degree, branch, academic year, target career, daily study hours (`0.5–12`), learning style, preparation timeline (`4–52` weeks), and multi-category skill proficiencies with inline & Pydantic validation.
- **7 Structured Career Tracks**: AI/ML Engineer, Data Scientist, Data Analyst, Python Developer, Full Stack Developer, Backend Developer, and Software Engineer—mapped with weighted requirements, prerequisites, target levels, suggested portfolio projects, and verified learning URLs.
- **Explainable Skill Gap Analyzer (`/skill-gap`)**: Transparent weighted readiness formula (`Earned Weight / Total Weight`), Strong/Weak/Missing breakdowns, per-skill `+X%` readiness gain impact, prerequisite-aware next recommendations, and Scikit-learn TF-IDF similarity across all 7 roles.
- **Dependency-Aware Career Roadmap (`/roadmap`)**: Kahn's topological sort ensures prerequisites precede dependent topics, dynamically chunks tasks to match daily study hours, explains schedule feasibility (`pace_note`), and allows adapting career/hours/timeline on the fly.
- **Weekly & Daily Planner (`/planner`)**: Filterable by week and status with real SQLite task completion tracking.
- **Live Progress Dashboard (`/dashboard`)**: Recharts visualizations and KPIs (readiness score, completion %, skills mastered, hours logged) computed directly from stored SQLite records.
- **Learning Resource Library (`/resources`)**: Filterable library of 66 verified links (Beginner/Intermediate/Advanced documentation, courses, guides, and practice platforms).
- **In-Memory PDF Resume Analyzer (`/resume`)**: Validates `.pdf` extension, MIME type, 5 MB limit, and `%PDF` signature; extracts skills in-memory with `pdfplumber` + boundary matching + TF-IDF role similarity without saving files to disk. Includes a one-click **Sample Student Resume PDF** test.
- **Internship Readiness Checklist (`/internship-readiness`)**: Persistent 8-category pre-application checklist (DSA, Programming, Core Technical Skills, Projects, GitHub, Resume, Communication, Interview Preparation).
- **Career Path Comparison (`/compare`)**: Side-by-side comparison of two careers on readiness, shared/unique skills, projects, and estimated learning effort (explicitly labeled as an estimate).

---

## Technology Stack

- **Frontend**: React 18, Vite 7, JavaScript, Tailwind CSS 3, Recharts, Lucide React, React Router DOM
- **Backend**: Python 3.10+ (tested on 3.14), FastAPI, Pydantic v2, SQLAlchemy 2.x, Uvicorn
- **Database**: SQLite (`backend/pathpilot.db`, auto-initialized and seeded on startup)
- **AI / ML Engine**: Scikit-learn (`TfidfVectorizer`, `cosine_similarity`), weighted rule-based scoring, Kahn's topological sorting, `pdfplumber`, `reportlab` (for sample demo PDF)

> **Zero Paid API Keys Required:** The entire platform runs locally with deterministic, transparent algorithms and never presents rule-based output as an LLM response.

---

## Installation & Local Setup

### Prerequisites
- Python 3.10 or newer
- Node.js 18 or newer and `npm`

### 1. Backend Setup

```bash
cd pathpilot-ai/backend
python3 -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Start the FastAPI backend (automatically creates and seeds `pathpilot.db` on first boot):

```bash
cd pathpilot-ai/backend
.venv/bin/uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- Health Check: `http://127.0.0.1:8000/api/health`
- Interactive OpenAPI Docs: `http://127.0.0.1:8000/docs`

### 2. Frontend Setup

In a second terminal:

```bash
cd pathpilot-ai/frontend
npm install
npm run dev
```

Open **`http://localhost:5173`** in your browser.

---

## Production Build & Deployment Notes

1. **Build Frontend Static Bundle:**
   ```bash
   cd pathpilot-ai/frontend
   npm run build
   ```
   Outputs optimized static assets into `frontend/dist/`.
2. **Environment Configuration:**
   Copy `.env.example` to `.env` and configure `DATABASE_URL`, `CORS_ORIGINS`, and `MAX_RESUME_SIZE_MB` for your hosting environment.
3. **Production Backend Process:**
   ```bash
   cd pathpilot-ai/backend
   .venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 2
   ```
   For multi-instance production hosting, swap `DATABASE_URL` to PostgreSQL and serve `frontend/dist/` behind Nginx or a static CDN proxying `/api` to FastAPI.

---

## Running Automated Tests

```bash
cd pathpilot-ai/backend
.venv/bin/pytest -v
```

Verify the frontend production bundle:

```bash
cd pathpilot-ai/frontend
npm run build
```

---

## Demo Walkthrough (Sample Data Only)

1. Open `http://localhost:5173`.
2. Click **Explore Sample Demo Flow** (loads `Aarav Sharma (Sample Demo)`) or click **Start Your Assessment** to create a fresh profile.
3. Choose **AI/ML Engineer**, pick current skills & proficiency levels, and submit.
4. Review the weighted formula breakdown and `+X% gain` recommendations in **Skill Gap Analyzer**.
5. Open **Career Roadmap** to view the topological sequence, schedule adaptation note, portfolio projects, and weekly milestones.
6. Check off tasks in **Weekly Planner** and verify **Progress Dashboard** updates live from SQLite.
7. Open **Resume Analyzer** and click **Test With Sample Student Resume PDF** (or upload your own `.pdf`).
8. Finish in **Internship Readiness** and **Career Compare**.

---

## Documentation

- [Architecture & System Diagram](docs/ARCHITECTURE.md)
- [Database Schema](docs/DATABASE_SCHEMA.md)
- [API Documentation](docs/API_DOCUMENTATION.md)
- [AI Recommendation & Roadmap Algorithms](docs/AI_ALGORITHM.md)
- [Hackathon Submission & Demo Script](docs/HACKATHON_SUBMISSION.md)

---

## Known Limitations

- **Image-only PDFs**: `pdfplumber` parses selectable text only; scanned PDFs without embedded text return a clear `422` guidance error.
- **No User Authentication**: Student profiles are stored locally in SQLite without login accounts so students and judges can test immediately.
- **Estimated Study Hours**: Learning duration figures are transparent heuristics based on base skill hours and proficiency gaps, not guarantees.
