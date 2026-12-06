from datetime import date, datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class JobMatchRequest(BaseModel):
    job_listing_id: Optional[int] = None
    target_title: str = Field(..., min_length=2, max_length=255)
    job_description: str = Field(..., min_length=20)


class ApplicationCreateRequest(BaseModel):
    job_listing_id: Optional[int] = None
    company: str = Field(..., min_length=1, max_length=200)
    position: str = Field(..., min_length=1, max_length=255)
    location: Optional[str] = Field(None, max_length=200)
    application_date: date
    job_url: Optional[str] = Field(None, max_length=512)
    status: str = Field("Applied", pattern="^(Saved|Applied|Assessment|Interview|Selected|Rejected)$")
    interview_date: Optional[datetime] = None
    notes: Optional[str] = None


class ApplicationUpdateRequest(BaseModel):
    company: Optional[str] = Field(None, max_length=200)
    position: Optional[str] = Field(None, max_length=255)
    location: Optional[str] = Field(None, max_length=200)
    application_date: Optional[date] = None
    job_url: Optional[str] = Field(None, max_length=512)
    status: Optional[str] = Field(None, pattern="^(Saved|Applied|Assessment|Interview|Selected|Rejected)$")
    interview_date: Optional[datetime] = None
    notes: Optional[str] = None


class JobAlertCreateRequest(BaseModel):
    title: str = Field(..., min_length=2, max_length=200)
    preferred_roles: List[str] = []
    preferred_locations: List[str] = []
    required_skills: List[str] = []
    job_type: Optional[str] = None
    email_enabled: bool = False
