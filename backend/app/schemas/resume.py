from datetime import datetime
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class ResumeAnalyzeRequest(BaseModel):
    resume_id: int
    target_role: Optional[str] = Field(None, max_length=200)
    target_job_description: Optional[str] = None


class ResumeResponse(BaseModel):
    id: int
    original_filename: str
    mime_type: str
    file_size_bytes: int
    parsed_sections: Dict[str, Any]
    extracted_text_preview: str
    created_at: datetime


class ResumeAnalysisResponse(BaseModel):
    id: int
    resume_id: int
    target_role: Optional[str] = None
    ats_score: int
    ats_breakdown: Dict[str, Any]
    score_methodology: str
    summary: str
    strengths: List[str]
    weaknesses: List[str]
    missing_sections: List[str]
    technical_skills_found: List[str]
    soft_skills_found: List[str]
    missing_keywords: List[str]
    improvement_recommendations: List[str]
    formatting_suggestions: List[str]
    ats_compatibility_notes: str
    improved_resume_draft: Optional[str] = None
    ai_model_used: str
    is_ai_generated: bool
    created_at: datetime

    model_config = {"from_attributes": True}
