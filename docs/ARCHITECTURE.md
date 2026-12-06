# PathPilot AI — Architecture Overview

PathPilot AI uses a clean, modular 3-tier architecture designed for maintainability, local reliability, and easy explanation during hackathon judging and academic vivas.

## System Architecture Diagram

```mermaid
flowchart TB
    subgraph Client["Frontend (React 18 + Vite + Tailwind CSS)"]
        Pages["10 Feature Pages<br/>(Assessment, Gap, Roadmap, Planner, Dashboard,<br/>Resources, Resume, Readiness, Compare)"]
        Ctx["StudentContext<br/>(Active Student + Roadmap State)"]
        ApiClient["Fetch API Client (/api/*)"]
        Pages --> Ctx
        Pages --> ApiClient
    end

    subgraph Backend["Backend (FastAPI + Pydantic v2)"]
        Routers["API Routers (backend/app/api/)<br/>students, careers, analysis, roadmaps,<br/>dashboard, resources, resume, readiness"]
        Services["Service Layer (backend/app/services/)<br/>student_service, career_service,<br/>roadmap_service, dashboard_service"]
        Routers --> Services
    end

    subgraph Engine["Local AI & NLP Engine (backend/app/ai_engine/)"]
        Analyzer["analyzer.py<br/>Weighted Gap Score + TF-IDF Similarity"]
        Planner["roadmap_generator.py<br/>Kahn Topological Sort + Adaptive Chunker"]
        Resume["resume_parser.py<br/>In-Memory pdfplumber + Boundary + TF-IDF"]
        Compare["career_comparator.py<br/>Overlap & Effort Estimator"]
    end

    subgraph Storage["Persistence (SQLAlchemy 2.x + SQLite)"]
        Models["ORM Models (students, skills, careers,<br/>career_skill_requirements, roadmaps,<br/>roadmap_tasks, progress, learning_resources,<br/>internship_checks)"]
        SQLite[("pathpilot.db<br/>PRAGMA foreign_keys=ON")]
        Models --> SQLite
    end

    ApiClient -->|"HTTP / JSON & Multipart PDF"| Routers
    Services --> Engine
    Services --> Models
```

## Module Responsibilities

- **`backend/app/datasets/career_data.py`**: Structured dataset of 7 careers, 20 technical skill clusters, prerequisites, aliases, 66 verified external learning resources, and the 8-category internship readiness checklist.
- **`backend/app/ai_engine/`**: Pure Python + Scikit-learn algorithms completely decoupled from HTTP routes.
- **`backend/app/services/`**: Orchestrates database transactions and delegates analytical computation to `ai_engine`.
- **`backend/app/api/`**: Thin FastAPI routers handling HTTP status codes, query filters, and safe in-memory PDF upload checks.
- **`frontend/src/context/StudentContext.jsx`**: Persists the active student ID in `localStorage` and synchronizes profile/roadmap updates across pages.
