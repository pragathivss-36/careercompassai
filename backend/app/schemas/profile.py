from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class ProfileUpdateRequest(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    phone_number: Optional[str] = Field(None, max_length=50)
    college_university: Optional[str] = Field(None, max_length=255)
    degree: Optional[str] = Field(None, max_length=120)
    department: Optional[str] = Field(None, max_length=120)
    graduation_year: Optional[int] = Field(None, ge=1990, le=2040)
    current_academic_year: Optional[str] = Field(None, max_length=60)
    cgpa: Optional[float] = Field(None, ge=0.0, le=10.0)
    technical_skills: Optional[List[str]] = None
    soft_skills: Optional[List[str]] = None
    interests: Optional[List[str]] = None
    career_goals: Optional[str] = None
    preferred_job_roles: Optional[List[str]] = None
    preferred_job_locations: Optional[List[str]] = None
    experience_level: Optional[str] = Field(None, max_length=60)
    github_username: Optional[str] = Field(None, max_length=120)
    linkedin_url: Optional[str] = Field(None, max_length=255)
    weekly_learning_hours: Optional[int] = Field(None, ge=1, le=80)
    preferred_language: Optional[str] = Field(None, max_length=20)
    complete_onboarding: Optional[bool] = None


class ProfileResponse(BaseModel):
    id: int
    user_id: int
    full_name: str
    email: str
    phone_number: Optional[str] = None
    college_university: Optional[str] = None
    degree: Optional[str] = None
    department: Optional[str] = None
    graduation_year: Optional[int] = None
    current_academic_year: Optional[str] = None
    cgpa: Optional[float] = None
    technical_skills: List[str] = []
    soft_skills: List[str] = []
    interests: List[str] = []
    career_goals: Optional[str] = None
    preferred_job_roles: List[str] = []
    preferred_job_locations: List[str] = []
    experience_level: str = "Fresher / Student"
    github_username: Optional[str] = None
    linkedin_url: Optional[str] = None
    weekly_learning_hours: int = 10
    profile_completion: int = 0
    onboarding_completed: bool = False
    preferred_language: str = "en"
    updated_at: datetime

    model_config = {"from_attributes": True}
