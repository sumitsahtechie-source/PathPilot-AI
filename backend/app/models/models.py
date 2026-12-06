"""SQLAlchemy ORM models for PathPilot AI."""

from datetime import datetime, timezone
from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database.session import Base


def utc_now() -> datetime:
    return datetime.now(timezone.utc)


class Skill(Base):
    __tablename__ = "skills"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    name = Column(String(120), nullable=False)
    category = Column(String(80), nullable=False, index=True)
    description = Column(Text, nullable=False)
    base_learning_hours = Column(Integer, nullable=False, default=20)
    prerequisites_json = Column(JSON, nullable=False, default=list)
    aliases_json = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    career_requirements = relationship(
        "CareerSkillRequirement", back_populates="skill", cascade="all, delete-orphan"
    )
    resources = relationship(
        "LearningResource", back_populates="skill", cascade="all, delete-orphan"
    )
    student_skills = relationship(
        "StudentSkill", back_populates="skill", cascade="all, delete-orphan"
    )


class Career(Base):
    __tablename__ = "careers"

    id = Column(Integer, primary_key=True, index=True)
    slug = Column(String(80), unique=True, nullable=False, index=True)
    title = Column(String(120), nullable=False)
    tagline = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    suggested_projects_json = Column(JSON, nullable=False, default=list)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    skill_requirements = relationship(
        "CareerSkillRequirement", back_populates="career", cascade="all, delete-orphan"
    )
    students = relationship("Student", back_populates="target_career")
    roadmaps = relationship("Roadmap", back_populates="career")


class CareerSkillRequirement(Base):
    __tablename__ = "career_skill_requirements"
    __table_args__ = (UniqueConstraint("career_id", "skill_id", name="uq_career_skill"),)

    id = Column(Integer, primary_key=True, index=True)
    career_id = Column(Integer, ForeignKey("careers.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    importance = Column(String(30), nullable=False)  # core, important, supporting
    weight = Column(Integer, nullable=False)  # 1-10 weighted score contribution
    target_level = Column(Integer, nullable=False)  # 1=Beginner..4=Expert
    phase = Column(String(30), nullable=False)  # Beginner, Intermediate, Advanced
    why_required = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    career = relationship("Career", back_populates="skill_requirements")
    skill = relationship("Skill", back_populates="career_requirements")


class LearningResource(Base):
    __tablename__ = "learning_resources"

    id = Column(Integer, primary_key=True, index=True)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False)
    url = Column(String(500), nullable=False)
    resource_type = Column(String(50), nullable=False)  # Documentation, Course, Practice, Project
    level = Column(String(30), nullable=False)  # Beginner, Intermediate, Advanced
    platform = Column(String(80), nullable=False)
    is_free = Column(Boolean, nullable=False, default=True)
    description = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    skill = relationship("Skill", back_populates="resources")


class Student(Base):
    __tablename__ = "students"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    degree = Column(String(100), nullable=False)
    branch = Column(String(100), nullable=False)
    academic_year = Column(String(40), nullable=False)
    target_career_id = Column(Integer, ForeignKey("careers.id"), nullable=False)
    daily_hours = Column(Float, nullable=False)
    learning_style = Column(String(40), nullable=False)
    timeline_weeks = Column(Integer, nullable=False)
    is_sample = Column(Boolean, nullable=False, default=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    target_career = relationship("Career", back_populates="students")
    skills = relationship(
        "StudentSkill", back_populates="student", cascade="all, delete-orphan"
    )
    roadmaps = relationship(
        "Roadmap", back_populates="student", cascade="all, delete-orphan"
    )
    progress_records = relationship(
        "Progress", back_populates="student", cascade="all, delete-orphan"
    )
    internship_checks = relationship(
        "InternshipCheck", back_populates="student", cascade="all, delete-orphan"
    )


class StudentSkill(Base):
    __tablename__ = "student_skills"
    __table_args__ = (UniqueConstraint("student_id", "skill_id", name="uq_student_skill"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="CASCADE"), nullable=False)
    proficiency_level = Column(Integer, nullable=False)  # 1..4
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    student = relationship("Student", back_populates="skills")
    skill = relationship("Skill", back_populates="student_skills")


class Roadmap(Base):
    __tablename__ = "roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    career_id = Column(Integer, ForeignKey("careers.id"), nullable=False)
    title = Column(String(200), nullable=False)
    total_weeks = Column(Integer, nullable=False)
    daily_hours = Column(Float, nullable=False)
    total_estimated_hours = Column(Float, nullable=False)
    readiness_at_generation = Column(Float, nullable=False)
    summary_json = Column(JSON, nullable=False, default=dict)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    student = relationship("Student", back_populates="roadmaps")
    career = relationship("Career", back_populates="roadmaps")
    tasks = relationship(
        "RoadmapTask",
        back_populates="roadmap",
        cascade="all, delete-orphan",
        order_by="RoadmapTask.order_index",
    )
    progress_records = relationship(
        "Progress", back_populates="roadmap", cascade="all, delete-orphan"
    )


class RoadmapTask(Base):
    __tablename__ = "roadmap_tasks"

    id = Column(Integer, primary_key=True, index=True)
    roadmap_id = Column(Integer, ForeignKey("roadmaps.id", ondelete="CASCADE"), nullable=False)
    skill_id = Column(Integer, ForeignKey("skills.id", ondelete="SET NULL"), nullable=True)
    week_number = Column(Integer, nullable=False, index=True)
    day_number = Column(Integer, nullable=False)
    phase = Column(String(30), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=False)
    task_type = Column(String(50), nullable=False)  # Concept, Practice, Project, Review
    practice_exercise = Column(Text, nullable=False)
    estimated_hours = Column(Float, nullable=False)
    priority = Column(String(20), nullable=False)  # High, Medium, Low
    order_index = Column(Integer, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utc_now, nullable=False)

    roadmap = relationship("Roadmap", back_populates="tasks")
    skill = relationship("Skill")
    progress_records = relationship(
        "Progress", back_populates="task", cascade="all, delete-orphan"
    )


class Progress(Base):
    __tablename__ = "progress"
    __table_args__ = (UniqueConstraint("student_id", "task_id", name="uq_student_task_progress"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    roadmap_id = Column(Integer, ForeignKey("roadmaps.id", ondelete="CASCADE"), nullable=False)
    task_id = Column(Integer, ForeignKey("roadmap_tasks.id", ondelete="CASCADE"), nullable=False)
    completed = Column(Boolean, nullable=False, default=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    student = relationship("Student", back_populates="progress_records")
    roadmap = relationship("Roadmap", back_populates="progress_records")
    task = relationship("RoadmapTask", back_populates="progress_records")


class InternshipCheck(Base):
    __tablename__ = "internship_checks"
    __table_args__ = (UniqueConstraint("student_id", "item_key", name="uq_student_check_item"),)

    id = Column(Integer, primary_key=True, index=True)
    student_id = Column(Integer, ForeignKey("students.id", ondelete="CASCADE"), nullable=False)
    item_key = Column(String(80), nullable=False)
    completed = Column(Boolean, nullable=False, default=False)
    updated_at = Column(DateTime(timezone=True), default=utc_now, onupdate=utc_now, nullable=False)

    student = relationship("Student", back_populates="internship_checks")
