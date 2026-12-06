"""Pydantic v2 request and response schemas for PathPilot AI."""

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field, field_validator


LEARNING_STYLES = Literal["hands-on", "visual", "reading", "structured"]
ACADEMIC_YEARS = Literal["1st Year", "2nd Year", "3rd Year", "4th Year", "Graduate"]


class SkillItemOut(BaseModel):
    id: int
    slug: str
    name: str
    category: str
    description: str
    base_learning_hours: int
    prerequisites: List[str] = Field(default_factory=list)


class LearningResourceOut(BaseModel):
    id: int
    skill_id: int
    skill_slug: str
    skill_name: str
    title: str
    url: str
    resource_type: str
    level: str
    platform: str
    is_free: bool
    description: str


class CareerRequirementOut(BaseModel):
    skill_id: int
    skill_slug: str
    skill_name: str
    category: str
    importance: str
    weight: int
    target_level: int
    target_level_label: str
    phase: str
    why_required: str
    prerequisites: List[str] = Field(default_factory=list)
    base_learning_hours: int


class SuggestedProjectOut(BaseModel):
    title: str
    difficulty: str
    skills: List[str]
    description: str


class CareerSummaryOut(BaseModel):
    id: int
    slug: str
    title: str
    tagline: str
    description: str
    skill_count: int
    total_base_hours: int


class CareerDetailOut(BaseModel):
    id: int
    slug: str
    title: str
    tagline: str
    description: str
    suggested_projects: List[SuggestedProjectOut]
    requirements: List[CareerRequirementOut]
    resources: List[LearningResourceOut]


class StudentSkillInput(BaseModel):
    skill_slug: str = Field(..., min_length=1, max_length=80)
    proficiency_level: int = Field(..., ge=1, le=4)


class StudentSkillOut(BaseModel):
    skill_id: int
    skill_slug: str
    skill_name: str
    category: str
    proficiency_level: int
    proficiency_label: str


class StudentCreateRequest(BaseModel):
    name: str = Field(..., min_length=2, max_length=120)
    degree: str = Field(..., min_length=2, max_length=100)
    branch: str = Field(..., min_length=2, max_length=100)
    academic_year: ACADEMIC_YEARS
    target_career_slug: str = Field(..., min_length=2, max_length=80)
    daily_hours: float = Field(..., ge=0.5, le=12.0)
    learning_style: LEARNING_STYLES
    timeline_weeks: int = Field(..., ge=4, le=52)
    skills: List[StudentSkillInput] = Field(default_factory=list)

    @field_validator("name", "degree", "branch")
    @classmethod
    def strip_non_empty(cls, value: str) -> str:
        cleaned = value.strip()
        if len(cleaned) < 2:
            raise ValueError("Field must contain at least 2 non-whitespace characters.")
        return cleaned


class StudentOut(BaseModel):
    id: int
    name: str
    degree: str
    branch: str
    academic_year: str
    target_career_id: int
    target_career_slug: str
    target_career_title: str
    daily_hours: float
    learning_style: str
    timeline_weeks: int
    is_sample: bool
    skills: List[StudentSkillOut]
    latest_roadmap_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime


class SkillAnalysisRequest(BaseModel):
    student_id: Optional[int] = None
    target_career_slug: Optional[str] = None
    skills: Optional[List[StudentSkillInput]] = None


class AnalyzedSkillItem(BaseModel):
    skill_id: int
    skill_slug: str
    skill_name: str
    category: str
    importance: str
    weight: int
    current_level: int
    current_level_label: str
    target_level: int
    target_level_label: str
    gap_levels: int
    fulfillment_ratio: float
    weighted_earned: float
    weighted_max: float
    status: Literal["Strong", "Weak", "Missing"]
    priority_score: float
    priority_label: Literal["High", "Medium", "Low", "Completed"]
    phase: str
    prerequisites: List[str]
    prerequisites_met: bool
    why_recommended: str
    next_action: str
    estimated_remaining_hours: float
    readiness_gain_pct: float = 0.0


class CareerSimilarityItem(BaseModel):
    career_slug: str
    career_title: str
    similarity_score: float


class ReadinessCalculationBreakdown(BaseModel):
    formula: str
    total_weight: float
    earned_weight: float
    readiness_percentage: float
    strong_count: int
    weak_count: int
    missing_count: int
    similarity_note: str


class SkillAnalysisResponse(BaseModel):
    career_id: int
    career_slug: str
    career_title: str
    readiness_score: float
    readiness_band: str
    calculation_breakdown: ReadinessCalculationBreakdown
    strong_skills: List[AnalyzedSkillItem]
    existing_developing_skills: List[AnalyzedSkillItem]
    weak_skills: List[AnalyzedSkillItem]
    missing_skills: List[AnalyzedSkillItem]
    recommended_next_skills: List[AnalyzedSkillItem]
    all_skills_breakdown: List[AnalyzedSkillItem]
    career_profile_similarities: List[CareerSimilarityItem]


class RoadmapGenerateRequest(BaseModel):
    student_id: int
    target_career_slug: Optional[str] = None
    daily_hours: Optional[float] = Field(default=None, ge=0.5, le=12.0)
    timeline_weeks: Optional[int] = Field(default=None, ge=4, le=52)
    learning_style: Optional[LEARNING_STYLES] = None


class RoadmapTaskOut(BaseModel):
    id: int
    roadmap_id: int
    skill_id: Optional[int]
    skill_slug: Optional[str]
    skill_name: Optional[str]
    week_number: int
    day_number: int
    phase: str
    title: str
    description: str
    task_type: str
    practice_exercise: str
    estimated_hours: float
    priority: str
    order_index: int
    completed: bool
    completed_at: Optional[datetime] = None
    notes: Optional[str] = None
    resources: List[LearningResourceOut] = Field(default_factory=list)


class WeekMilestoneOut(BaseModel):
    week_number: int
    phase: str
    goal: str
    total_hours: float
    completed_tasks: int
    total_tasks: int
    tasks: List[RoadmapTaskOut]


class RoadmapOut(BaseModel):
    id: int
    student_id: int
    student_name: str
    career_id: int
    career_slug: str
    career_title: str
    title: str
    total_weeks: int
    daily_hours: float
    total_estimated_hours: float
    readiness_at_generation: float
    learning_sequence: List[Dict[str, Any]]
    phase_summaries: List[Dict[str, Any]]
    recommended_projects: List[SuggestedProjectOut]
    pace_note: str = ""
    weekly_milestones: List[WeekMilestoneOut]
    total_tasks: int
    completed_tasks: int
    completion_percentage: float
    created_at: datetime


class ProgressUpdateRequest(BaseModel):
    student_id: int
    roadmap_id: int
    task_id: int
    completed: bool
    notes: Optional[str] = Field(default=None, max_length=500)


class ProgressUpdateResponse(BaseModel):
    student_id: int
    roadmap_id: int
    task_id: int
    completed: bool
    completed_at: Optional[datetime] = None
    roadmap_completion_percentage: float
    completed_tasks: int
    total_tasks: int


class DashboardWeeklyPoint(BaseModel):
    week: str
    planned_tasks: int
    completed_tasks: int
    completion_rate: float
    planned_hours: float
    completed_hours: float


class DashboardPhasePoint(BaseModel):
    phase: str
    completed: int
    remaining: int
    total: int


class DashboardResponse(BaseModel):
    student_id: int
    student_name: str
    target_career_slug: str
    target_career_title: str
    active_roadmap_id: Optional[int]
    overall_progress_pct: float
    skills_completed: int
    skills_remaining: int
    total_career_skills: int
    weekly_completion_rate: float
    roadmap_tasks_completed: int
    roadmap_tasks_total: int
    hours_completed: float
    hours_remaining: float
    career_readiness_score: float
    readiness_band: str
    weekly_progress_series: List[DashboardWeeklyPoint]
    phase_breakdown: List[DashboardPhasePoint]
    skill_status_counts: Dict[str, int]
    recent_completed_tasks: List[Dict[str, Any]]


class ResumeAnalyzeResponse(BaseModel):
    filename: str
    file_size_bytes: int
    extracted_char_count: int
    target_career_slug: str
    target_career_title: str
    detected_skills: List[Dict[str, Any]]
    missing_skills: List[Dict[str, Any]]
    suggested_improvements: List[str]
    skill_match_summary: Dict[str, Any]
    extraction_method: str


class InternshipChecklistItemOut(BaseModel):
    key: str
    category: str
    title: str
    description: str
    priority: str
    verification_tip: str
    completed: bool


class InternshipReadinessResponse(BaseModel):
    student_id: Optional[int] = None
    total_items: int
    completed_items: int
    readiness_percentage: float
    categories: Dict[str, List[InternshipChecklistItemOut]]
    items: List[InternshipChecklistItemOut]


class InternshipToggleRequest(BaseModel):
    student_id: int
    item_key: str = Field(..., min_length=1, max_length=80)
    completed: bool


class CareerCompareRequest(BaseModel):
    career_a_slug: str
    career_b_slug: str
    student_id: Optional[int] = None
    skills: Optional[List[StudentSkillInput]] = None
    daily_hours: float = Field(default=2.0, ge=0.5, le=12.0)


class CareerCompareColumn(BaseModel):
    career_slug: str
    career_title: str
    tagline: str
    required_skill_count: int
    strong_skills_count: int
    gap_skills_count: int
    current_readiness_score: float
    estimated_learning_hours: float
    estimated_weeks_at_daily_hours: float
    effort_disclaimer: str
    top_missing_skills: List[str]
    suggested_projects: List[SuggestedProjectOut]


class CareerCompareResponse(BaseModel):
    career_a: CareerCompareColumn
    career_b: CareerCompareColumn
    shared_skills: List[str]
    unique_to_a: List[str]
    unique_to_b: List[str]
    recommendation_note: str
