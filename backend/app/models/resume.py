from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base, JSONType
from app.models.user import utcnow


class Resume(Base):
    __tablename__ = "resumes"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    original_filename = Column(String(255), nullable=False)
    stored_filename = Column(String(255), nullable=False)
    storage_path = Column(String(512), nullable=False)
    mime_type = Column(String(120), nullable=False)
    file_size_bytes = Column(Integer, nullable=False)
    extracted_text = Column(Text, nullable=False)
    parsed_sections = Column(JSONType, default=dict, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    user = relationship("User", back_populates="resumes")
    analyses = relationship("ResumeAnalysis", back_populates="resume", cascade="all, delete-orphan")


class ResumeAnalysis(Base):
    __tablename__ = "resume_analyses"

    id = Column(Integer, primary_key=True, index=True)
    resume_id = Column(Integer, ForeignKey("resumes.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    target_role = Column(String(200), nullable=True)
    target_job_description = Column(Text, nullable=True)
    ats_score = Column(Integer, nullable=False)
    ats_breakdown = Column(JSONType, default=dict, nullable=False)
    score_methodology = Column(Text, nullable=False)
    summary = Column(Text, nullable=False)
    strengths = Column(JSONType, default=list, nullable=False)
    weaknesses = Column(JSONType, default=list, nullable=False)
    missing_sections = Column(JSONType, default=list, nullable=False)
    technical_skills_found = Column(JSONType, default=list, nullable=False)
    soft_skills_found = Column(JSONType, default=list, nullable=False)
    missing_keywords = Column(JSONType, default=list, nullable=False)
    improvement_recommendations = Column(JSONType, default=list, nullable=False)
    formatting_suggestions = Column(JSONType, default=list, nullable=False)
    ats_compatibility_notes = Column(Text, nullable=False)
    improved_resume_draft = Column(Text, nullable=True)
    ai_model_used = Column(String(120), nullable=False)
    is_ai_generated = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    resume = relationship("Resume", back_populates="analyses")
