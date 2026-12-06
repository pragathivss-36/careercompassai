from sqlalchemy import Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, String, Text, UniqueConstraint

from app.core.database import Base, JSONType
from app.models.user import utcnow


class JobListing(Base):
    __tablename__ = "job_listings"

    id = Column(Integer, primary_key=True, index=True)
    external_id = Column(String(200), nullable=True, index=True)
    title = Column(String(255), nullable=False)
    company = Column(String(200), nullable=False)
    location = Column(String(200), nullable=False)
    job_type = Column(String(60), default="full-time", nullable=False)
    experience_level = Column(String(80), default="Fresher", nullable=False)
    required_skills = Column(JSONType, default=list, nullable=False)
    eligibility = Column(Text, nullable=True)
    description = Column(Text, nullable=False)
    source = Column(String(150), nullable=False)
    is_demo = Column(Boolean, default=False, nullable=False)
    published_at = Column(DateTime(timezone=True), nullable=True)
    application_url = Column(String(512), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class JobMatch(Base):
    __tablename__ = "job_matches"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_listing_id = Column(Integer, ForeignKey("job_listings.id", ondelete="SET NULL"), nullable=True, index=True)
    target_title = Column(String(255), nullable=False)
    job_description_input = Column(Text, nullable=False)
    match_percentage = Column(Float, nullable=False)
    matching_skills = Column(JSONType, default=list, nullable=False)
    missing_skills = Column(JSONType, default=list, nullable=False)
    eligibility_observations = Column(Text, nullable=False)
    improvement_suggestions = Column(JSONType, default=list, nullable=False)
    matching_criteria_explanation = Column(Text, nullable=False)
    ai_model_used = Column(String(120), nullable=False)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class SavedJob(Base):
    __tablename__ = "saved_jobs"
    __table_args__ = (UniqueConstraint("user_id", "job_listing_id", name="uq_saved_job"),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_listing_id = Column(Integer, ForeignKey("job_listings.id", ondelete="CASCADE"), nullable=False, index=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)


class JobApplication(Base):
    __tablename__ = "job_applications"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    job_listing_id = Column(Integer, ForeignKey("job_listings.id", ondelete="SET NULL"), nullable=True, index=True)
    company = Column(String(200), nullable=False)
    position = Column(String(255), nullable=False)
    location = Column(String(200), nullable=True)
    application_date = Column(Date, nullable=False)
    job_url = Column(String(512), nullable=True)
    status = Column(String(40), default="Saved", nullable=False, index=True)
    interview_date = Column(DateTime(timezone=True), nullable=True)
    notes = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)


class JobAlert(Base):
    __tablename__ = "job_alerts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(200), nullable=False)
    preferred_roles = Column(JSONType, default=list, nullable=False)
    preferred_locations = Column(JSONType, default=list, nullable=False)
    required_skills = Column(JSONType, default=list, nullable=False)
    job_type = Column(String(60), nullable=True)
    is_active = Column(Boolean, default=True, nullable=False)
    email_enabled = Column(Boolean, default=False, nullable=False)
    last_checked_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)
