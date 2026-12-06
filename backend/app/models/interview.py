from sqlalchemy import Column, DateTime, Float, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from app.core.database import Base, JSONType
from app.models.user import utcnow


class MockInterview(Base):
    __tablename__ = "mock_interviews"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    target_role = Column(String(200), nullable=False)
    experience_level = Column(String(80), nullable=False)
    interview_type = Column(String(40), nullable=False)
    difficulty = Column(String(40), nullable=False)
    status = Column(String(40), default="in_progress", nullable=False)
    current_question_index = Column(Integer, default=1, nullable=False)
    total_questions = Column(Integer, default=5, nullable=False)
    average_score = Column(Float, nullable=True)
    summary_feedback = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)
    updated_at = Column(DateTime(timezone=True), default=utcnow, onupdate=utcnow, nullable=False)

    answers = relationship("InterviewAnswer", back_populates="interview", cascade="all, delete-orphan")


class InterviewAnswer(Base):
    __tablename__ = "interview_answers"

    id = Column(Integer, primary_key=True, index=True)
    interview_id = Column(Integer, ForeignKey("mock_interviews.id", ondelete="CASCADE"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    question_number = Column(Integer, nullable=False)
    question_text = Column(Text, nullable=False)
    question_category = Column(String(80), nullable=False)
    user_answer = Column(Text, nullable=True)
    overall_score = Column(Float, nullable=True)
    rubric_scores = Column(JSONType, default=dict, nullable=False)
    strengths = Column(JSONType, default=list, nullable=False)
    weaknesses = Column(JSONType, default=list, nullable=False)
    suggested_improvements = Column(JSONType, default=list, nullable=False)
    stronger_example_answer = Column(Text, nullable=True)
    model_used = Column(String(120), nullable=True)
    answered_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), default=utcnow, nullable=False)

    interview = relationship("MockInterview", back_populates="answers")
