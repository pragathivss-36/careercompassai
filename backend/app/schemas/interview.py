from pydantic import BaseModel, Field


class MockInterviewStartRequest(BaseModel):
    target_role: str = Field(..., min_length=2, max_length=200)
    experience_level: str = Field("Fresher / Student", max_length=80)
    interview_type: str = Field("Mixed", pattern="^(Technical|HR|Mixed)$")
    difficulty: str = Field("Medium", pattern="^(Easy|Medium|Hard)$")
    total_questions: int = Field(5, ge=3, le=10)


class MockInterviewAnswerRequest(BaseModel):
    question_number: int = Field(..., ge=1, le=10)
    user_answer: str = Field(..., min_length=5, max_length=8000)
