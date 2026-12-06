from sqlalchemy import Boolean, Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base, JSONType
from app.models.user import utcnow


class CareerRecommendation(Base):
    __tablename__ = "career_recommendations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    career_title = Column(String(200), nullable=False)
    category = Column(String(120), nullable=False)
    description = Column(Text, nullable=False)
    required_skills = Column(JSONType, default=list, nullable=False)
    missing_skills = Column(JSONType, default=list, nullable=False)
    educational_requirements = Column(Text, nullable=False)
    recommended_projects = Column(JSONType, default=list, nullable=False)
    learning_resources = Column(JSONType, default=list, nullable=False)
    recommendation_reason = Column(Text, nullable=False)
    match_score = Column(Float, default=0.0, nullable=False)
    esco_onet_reference = Column(String(255), nullable=True)
    ai_model_used = Column(String(120), nullable=False)
    is_ai_generated = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class CareerRoadmap(Base):
    __tablename__ = "career_roadmaps"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    target_role = Column(String(200), nullable=False)
    experience_level = Column(String(80), nullable=False)
    weekly_hours = Column(Integer, default=10, nullable=False)
    estimated_total_weeks = Column(Integer, default=12, nullable=False)
    overview = Column(Text, nullable=False)
    esco_onet_alignment = Column(Text, nullable=True)
    phases = Column(JSONType, default=list, nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    ai_model_used = Column(String(120), nullable=False)
    is_ai_generated = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    milestones = relationship("RoadmapMilestone", back_populates="roadmap", cascade="all, delete-orphan")


class RoadmapMilestone(Base):
    __tablename__ = "roadmap_milestones"

    id = Column(Integer, primary_key=True, index=True)
    roadmap_id = Column(Integer, ForeignKey("career_roadmaps.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    phase_number = Column(Integer, default=1, nullable=False)
    phase_title = Column(String(200), nullable=False)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=False)
    skills_covered = Column(JSONType, default=list, nullable=False)
    recommended_projects = Column(JSONType, default=list, nullable=False)
    estimated_hours = Column(Integer, default=10, nullable=False)
    week_label = Column(String(80), nullable=True)
    is_completed = Column(Boolean, default=False, nullable=False)
    is_custom = Column(Boolean, default=False, nullable=False)
    completed_at = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    roadmap = relationship("CareerRoadmap", back_populates="milestones")
    resources = relationship("LearningResource", back_populates="milestone", cascade="all, delete-orphan")


class LearningResource(Base):
    __tablename__ = "learning_resources"

    id = Column(Integer, primary_key=True, index=True)
    milestone_id = Column(Integer, ForeignKey("roadmap_milestones.id", ondelete="CASCADE"), nullable=True, index=True)
    career_title = Column(String(200), nullable=True)
    title = Column(String(255), nullable=False)
    provider = Column(String(150), nullable=False)
    url = Column(String(512), nullable=False)
    resource_type = Column(String(60), default="documentation", nullable=False)
    is_verified = Column(Boolean, default=True, nullable=False)
    is_free_verified = Column(Boolean, default=False, nullable=False)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    milestone = relationship("RoadmapMilestone", back_populates="resources")
