from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class CareerRecommendRequest(BaseModel):
    focus_interests: Optional[List[str]] = None
    preferred_category: Optional[str] = None


class CareerRecommendationResponse(BaseModel):
    id: int
    career_title: str
    category: str
    description: str
    required_skills: List[str]
    missing_skills: List[str]
    educational_requirements: str
    recommended_projects: List[str]
    learning_resources: List[Dict[str, Any]]
    recommendation_reason: str
    match_score: float
    esco_onet_reference: Optional[str] = None
    ai_model_used: str
    is_ai_generated: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class GapAnalysisRequest(BaseModel):
    target_role: str = Field(..., min_length=2, max_length=200)
    custom_required_skills: Optional[List[str]] = None


class RoadmapGenerateRequest(BaseModel):
    target_role: str = Field(..., min_length=2, max_length=200)
    weekly_hours: int = Field(10, ge=2, le=60)
    experience_level: Optional[str] = None


class MilestoneUpdateRequest(BaseModel):
    is_completed: Optional[bool] = None
    notes: Optional[str] = None
    title: Optional[str] = None


class CustomMilestoneCreateRequest(BaseModel):
    roadmap_id: int
    phase_number: int = Field(1, ge=1, le=10)
    phase_title: str = Field("Personal Milestone", min_length=2, max_length=200)
    title: str = Field(..., min_length=2, max_length=255)
    description: str = Field("", max_length=2000)
    skills_covered: List[str] = []
    estimated_hours: int = Field(5, ge=1, le=200)
    week_label: Optional[str] = "Custom"
