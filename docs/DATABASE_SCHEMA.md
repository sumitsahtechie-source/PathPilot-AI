# Database Schema (`SQLite` + `SQLAlchemy ORM`)

Foreign-key constraints (`PRAGMA foreign_keys=ON`) are enforced on every SQLite connection.

## Tables & Relationships

1. **`skills`**
   - `id` (PK), `slug` (unique), `name`, `category`, `description`, `base_learning_hours`, `prerequisites_json`, `aliases_json`, `created_at`
2. **`careers`**
   - `id` (PK), `slug` (unique), `title`, `tagline`, `description`, `suggested_projects_json`, `created_at`
3. **`career_skill_requirements`**
   - `id` (PK), `career_id` (FK -> `careers.id`), `skill_id` (FK -> `skills.id`), `importance`, `weight` (1–10), `target_level` (1–4), `phase`, `why_required`, `created_at`
   - Unique constraint on `(career_id, skill_id)`.
4. **`learning_resources`**
   - `id` (PK), `skill_id` (FK -> `skills.id`), `title`, `url`, `resource_type`, `level`, `platform`, `is_free`, `description`, `created_at`
5. **`students`**
   - `id` (PK), `name`, `degree`, `branch`, `academic_year`, `target_career_id` (FK -> `careers.id`), `daily_hours`, `learning_style`, `timeline_weeks`, `is_sample`, `created_at`, `updated_at`
6. **`student_skills`**
   - `id` (PK), `student_id` (FK -> `students.id`), `skill_id` (FK -> `skills.id`), `proficiency_level` (1–4), `updated_at`
   - Unique constraint on `(student_id, skill_id)`.
7. **`roadmaps`**
   - `id` (PK), `student_id` (FK -> `students.id`), `career_id` (FK -> `careers.id`), `title`, `total_weeks`, `daily_hours`, `total_estimated_hours`, `readiness_at_generation`, `summary_json`, `created_at`
8. **`roadmap_tasks`**
   - `id` (PK), `roadmap_id` (FK -> `roadmaps.id`), `skill_id` (FK -> `skills.id`, nullable), `week_number`, `day_number`, `phase`, `title`, `description`, `task_type`, `practice_exercise`, `estimated_hours`, `priority`, `order_index`, `created_at`
9. **`progress`**
   - `id` (PK), `student_id` (FK -> `students.id`), `roadmap_id` (FK -> `roadmaps.id`), `task_id` (FK -> `roadmap_tasks.id`), `completed`, `completed_at`, `notes`, `updated_at`
   - Unique constraint on `(student_id, task_id)`.
10. **`internship_checks`**
    - `id` (PK), `student_id` (FK -> `students.id`), `item_key`, `completed`, `updated_at`
    - Unique constraint on `(student_id, item_key)`.
