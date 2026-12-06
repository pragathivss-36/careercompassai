from typing import Optional
from pydantic import BaseModel, Field


class CoverLetterGenerateRequest(BaseModel):
    document_type: str = Field(
        "cover_letter",
        pattern="^(cover_letter|internship_email|job_application_email|recruiter_outreach|follow_up_email)$",
    )
    target_job_title: str = Field(..., min_length=2, max_length=200)
    company_name: str = Field(..., min_length=1, max_length=200)
    job_description: Optional[str] = None
    tone: str = Field("Professional", max_length=60)


class CoverLetterUpdateRequest(BaseModel):
    subject_line: Optional[str] = Field(None, max_length=255)
    content: str = Field(..., min_length=10)


class GitHubAnalyzeRequest(BaseModel):
    github_input: str = Field(..., min_length=1, max_length=255)
    target_role: Optional[str] = Field(None, max_length=200)
