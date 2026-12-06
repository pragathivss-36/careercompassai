from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text

from app.core.database import Base, JSONType
from app.models.user import utcnow


class CoverLetter(Base):
    __tablename__ = "cover_letters"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    document_type = Column(String(60), default="cover_letter", nullable=False)
    target_job_title = Column(String(200), nullable=False)
    company_name = Column(String(200), nullable=False)
    job_description = Column(Text, nullable=True)
    tone = Column(String(60), default="Professional", nullable=False)
    subject_line = Column(String(255), nullable=True)
    content = Column(Text, nullable=False)
    model_used = Column(String(120), nullable=False)
    is_ai_generated = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class GitHubAnalysis(Base):
    __tablename__ = "github_analyses"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    github_username = Column(String(120), nullable=False)
    profile_url = Column(String(255), nullable=False)
    public_profile_data = Column(JSONType, default=dict, nullable=False)
    repositories_analyzed = Column(JSONType, default=list, nullable=False)
    languages_breakdown = Column(JSONType, default=dict, nullable=False)
    readme_quality_summary = Column(JSONType, default=dict, nullable=False)
    portfolio_score = Column(Float, default=0.0, nullable=False)
    ai_strengths = Column(JSONType, default=list, nullable=False)
    ai_improvement_suggestions = Column(JSONType, default=list, nullable=False)
    ai_project_recommendations = Column(JSONType, default=list, nullable=False)
    missing_portfolio_elements = Column(JSONType, default=list, nullable=False)
    career_relevance = Column(Text, nullable=False)
    model_used = Column(String(120), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
