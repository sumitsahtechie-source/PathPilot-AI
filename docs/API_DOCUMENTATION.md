# API Documentation

Base URL (local dev): `http://127.0.0.1:8000` (Swagger UI at `/docs`).

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Health check status |
| `POST` | `/api/students` | Create student profile + skill proficiencies (`201`) |
| `GET` | `/api/students` | List stored student profiles |
| `GET` | `/api/students/{student_id}` | Fetch student profile & latest roadmap id |
| `PUT` | `/api/students/{student_id}` | Update student profile & skills |
| `GET` | `/api/careers` | List all 7 career paths |
| `GET` | `/api/careers/{career_id}` | Get full career detail (supports numeric ID or slug) |
| `GET` | `/api/skills` | List all skills in catalog |
| `POST` | `/api/analyze-skills` | Run explainable weighted skill-gap analysis |
| `POST` | `/api/roadmaps/generate` | Generate & persist adaptive weekly/daily roadmap (`201`) |
| `GET` | `/api/roadmaps/{roadmap_id}` | Retrieve roadmap with tasks, resources, and completion state |
| `POST` | `/api/progress` | Mark a roadmap task complete/pending |
| `GET` | `/api/dashboard/{student_id}` | Compute live progress & readiness metrics from SQLite |
| `GET` | `/api/resources` | Filter resources by `skill`, `level`, `resource_type`, `search` |
| `POST` | `/api/resume/analyze` | Analyze uploaded PDF resume (multipart, max 5 MB, in-memory) |
| `GET` | `/api/resume/sample-pdf` | Download clearly labeled sample student PDF resume |
| `GET` | `/api/internship-readiness` | Fetch internship readiness checklist (`?student_id=`) |
| `POST` | `/api/internship-readiness/toggle` | Persist checklist item completion |
| `POST` | `/api/career/compare` | Compare two career paths side-by-side |
