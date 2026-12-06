from datetime import datetime, timezone
from typing import Any, Dict, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.interview import InterviewAnswer, MockInterview
from app.models.user import User, UserProfile
from app.schemas.interview import MockInterviewAnswerRequest, MockInterviewStartRequest
from app.services.ai_service import OpenRouterAIError, ai_service

router = APIRouter(prefix="/api/interviews", tags=["AI Mock Interview Coach"])


def _fallback_questions(role: str, interview_type: str, difficulty: str, total: int) -> List[Dict[str, str]]:
    tech_pool = [
        {"question": f"Explain a core project you built relevant to {role}. What architecture decisions did you make and why?", "category": "Technical"},
        {"question": f"How would you debug a slow or failing pipeline/API in a {role} production workflow ({difficulty} level)?", "category": "Technical"},
        {"question": f"Compare two key algorithms, data structures, or design patterns commonly used in {role}.", "category": "Technical"},
        {"question": f"How do you validate quality, edge cases, and reliability in your {role} work?", "category": "Technical"},
        {"question": f"Walk through how you would design a scalable feature from scratch for a {role} team.", "category": "Technical"},
    ]
    hr_pool = [
        {"question": "Tell me about yourself and what motivates you to pursue this career path.", "category": "HR"},
        {"question": "Describe a difficult team conflict or tight deadline you faced and how you handled it.", "category": "HR"},
        {"question": "Tell me about a time you made a technical mistake or received critical feedback. What did you change?", "category": "HR"},
        {"question": "How do you prioritize learning new tools when everything feels urgent?", "category": "HR"},
        {"question": "Where do you want to grow over the next 12 months in this role?", "category": "HR"},
    ]
    if interview_type == "Technical":
        pool = tech_pool
    elif interview_type == "HR":
        pool = hr_pool
    else:
        pool = [tech_pool[0], hr_pool[0], tech_pool[1], hr_pool[1], tech_pool[2], hr_pool[2]]
    return (pool * 2)[:total]


def _serialize_interview(iv: MockInterview, db: Session) -> Dict[str, Any]:
    answers = (
        db.query(InterviewAnswer)
        .filter(InterviewAnswer.interview_id == iv.id)
        .order_by(InterviewAnswer.question_number.asc())
        .all()
    )
    return {
        "id": iv.id,
        "target_role": iv.target_role,
        "experience_level": iv.experience_level,
        "interview_type": iv.interview_type,
        "difficulty": iv.difficulty,
        "status": iv.status,
        "current_question_index": iv.current_question_index,
        "total_questions": iv.total_questions,
        "average_score": iv.average_score,
        "summary_feedback": iv.summary_feedback,
        "created_at": iv.created_at,
        "questions": [
            {
                "id": a.id,
                "question_number": a.question_number,
                "question_text": a.question_text,
                "question_category": a.question_category,
                "user_answer": a.user_answer,
                "overall_score": a.overall_score,
                "rubric_scores": a.rubric_scores,
                "strengths": a.strengths,
                "weaknesses": a.weaknesses,
                "suggested_improvements": a.suggested_improvements,
                "stronger_example_answer": a.stronger_example_answer,
                "model_used": a.model_used,
                "answered_at": a.answered_at,
            }
            for a in answers
        ],
    }


@router.get("")
def list_interviews(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    sessions = (
        db.query(MockInterview)
        .filter(MockInterview.user_id == current_user.id)
        .order_by(MockInterview.created_at.desc())
        .all()
    )
    return [_serialize_interview(iv, db) for iv in sessions]


@router.post("/start", status_code=status.HTTP_201_CREATED)
async def start_mock_interview(
    payload: MockInterviewStartRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    questions = _fallback_questions(
        payload.target_role, payload.interview_type, payload.difficulty, payload.total_questions
    )

    if ai_service.is_configured:
        system_prompt = (
            "You are a senior technical interviewer. Generate realistic interview questions tailored to the candidate's target role, "
            "experience level, interview type, and difficulty. "
            "Return JSON: {\"questions\": [{\"question\": string, \"category\": \"Technical\"|\"HR\"}]}"
        )
        user_prompt = (
            f"Target Role: {payload.target_role}\n"
            f"Experience Level: {payload.experience_level}\n"
            f"Interview Type: {payload.interview_type}\n"
            f"Difficulty: {payload.difficulty}\n"
            f"Number of Questions: {payload.total_questions}\n"
            f"Candidate Skills: {profile.technical_skills if profile else []}"
        )
        try:
            ai_json, _, _ = await ai_service.generate_json(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                required_keys=["questions"],
            )
            gen = [
                q for q in (ai_json.get("questions") or [])
                if isinstance(q, dict) and q.get("question")
            ]
            if len(gen) >= 2:
                questions = gen[: payload.total_questions]
        except OpenRouterAIError:
            pass

    iv = MockInterview(
        user_id=current_user.id,
        target_role=payload.target_role,
        experience_level=payload.experience_level,
        interview_type=payload.interview_type,
        difficulty=payload.difficulty,
        status="in_progress",
        current_question_index=1,
        total_questions=len(questions),
    )
    db.add(iv)
    db.flush()

    for idx, q in enumerate(questions, start=1):
        db.add(
            InterviewAnswer(
                interview_id=iv.id,
                user_id=current_user.id,
                question_number=idx,
                question_text=str(q["question"]),
                question_category=str(q.get("category") or payload.interview_type),
            )
        )

    db.commit()
    db.refresh(iv)
    return _serialize_interview(iv, db)


@router.post("/{interview_id}/answer")
async def submit_interview_answer(
    interview_id: int,
    payload: MockInterviewAnswerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    iv = (
        db.query(MockInterview)
        .filter(MockInterview.id == interview_id, MockInterview.user_id == current_user.id)
        .first()
    )
    if not iv:
        raise HTTPException(status_code=404, detail="Mock interview session not found.")

    answer_row = (
        db.query(InterviewAnswer)
        .filter(
            InterviewAnswer.interview_id == iv.id,
            InterviewAnswer.question_number == payload.question_number,
        )
        .first()
    )
    if not answer_row:
        raise HTTPException(status_code=404, detail="Question not found in this session.")

    # Baseline deterministic rubric fallback
    words = len(payload.user_answer.split())
    base_score = min(8.2, max(4.5, round(4.5 + (words / 35.0), 1)))
    rubric = {
        "technical_correctness": base_score,
        "relevance": min(9.0, base_score + 0.4),
        "clarity": min(8.5, base_score),
        "communication": min(8.5, base_score + 0.2),
        "problem_solving": base_score,
    }
    overall_score = round(sum(rubric.values()) / 5.0, 1)
    strengths = ["Directly addressed the prompt with coherent phrasing."]
    weaknesses = ["Include specific metrics, trade-offs, or concrete examples to make the answer stronger."]
    improvements = [
        "Use the STAR method (Situation, Task, Action, Result) or State-Problem -> Approach -> Trade-off -> Outcome.",
        "Mention edge cases or measurable verification steps.",
    ]
    stronger_example = (
        f"A strong answer for '{answer_row.question_text[:80]}...' clearly states the problem context, "
        f"explains the exact technical or behavioral steps taken, highlights one trade-off considered, and closes with a measurable result."
    )
    model_used = "rubric-fallback (OPENROUTER_API_KEY not configured)"

    if ai_service.is_configured:
        system_prompt = (
            "You are a structured interview evaluator. Score the candidate's answer out of 10 on 5 rubric dimensions: "
            "technical_correctness, relevance, clarity, communication, problem_solving. "
            "Be constructive, honest, and specific. Return JSON with exact keys: "
            "rubric_scores ({technical_correctness, relevance, clarity, communication, problem_solving} numbers 0-10), "
            "overall_score (number 0-10), strengths ([string]), weaknesses ([string]), "
            "suggested_improvements ([string]), stronger_example_answer (string)."
        )
        user_prompt = (
            f"Role: {iv.target_role} | Level: {iv.experience_level} | Difficulty: {iv.difficulty}\n"
            f"Question ({answer_row.question_category}): {answer_row.question_text}\n"
            f"Candidate Answer:\n{payload.user_answer}"
        )
        try:
            ai_json, used_model, _ = await ai_service.generate_json(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                required_keys=["rubric_scores", "overall_score", "strengths", "suggested_improvements"],
            )
            model_used = used_model
            r_raw = ai_json.get("rubric_scores") or {}
            rubric = {
                "technical_correctness": float(r_raw.get("technical_correctness", overall_score)),
                "relevance": float(r_raw.get("relevance", overall_score)),
                "clarity": float(r_raw.get("clarity", overall_score)),
                "communication": float(r_raw.get("communication", overall_score)),
                "problem_solving": float(r_raw.get("problem_solving", overall_score)),
            }
            overall_score = round(float(ai_json.get("overall_score", sum(rubric.values()) / 5.0)), 1)
            strengths = [str(x) for x in (ai_json.get("strengths") or strengths)][:5]
            weaknesses = [str(x) for x in (ai_json.get("weaknesses") or weaknesses)][:5]
            improvements = [str(x) for x in (ai_json.get("suggested_improvements") or improvements)][:5]
            stronger_example = str(ai_json.get("stronger_example_answer") or stronger_example)
        except (OpenRouterAIError, ValueError, TypeError) as exc:
            model_used = f"rubric-fallback ({exc})"

    answer_row.user_answer = payload.user_answer.strip()
    answer_row.overall_score = overall_score
    answer_row.rubric_scores = rubric
    answer_row.strengths = strengths
    answer_row.weaknesses = weaknesses
    answer_row.suggested_improvements = improvements
    answer_row.stronger_example_answer = stronger_example
    answer_row.model_used = model_used
    answer_row.answered_at = datetime.now(timezone.utc)
    db.flush()

    all_answers = db.query(InterviewAnswer).filter(InterviewAnswer.interview_id == iv.id).all()
    answered = [a for a in all_answers if a.overall_score is not None]
    iv.average_score = round(sum(a.overall_score for a in answered) / len(answered), 1) if answered else None

    if len(answered) >= iv.total_questions:
        iv.status = "completed"
        iv.current_question_index = iv.total_questions
        iv.summary_feedback = (
            f"Completed {len(answered)}/{iv.total_questions} questions with an average rubric score of {iv.average_score}/10."
        )
    else:
        iv.current_question_index = min(iv.total_questions, payload.question_number + 1)

    db.commit()
    db.refresh(iv)
    return _serialize_interview(iv, db)
