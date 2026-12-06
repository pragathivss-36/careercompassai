from fastapi import APIRouter, Depends, HTTPException, Response, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.portfolio import CoverLetter
from app.models.resume import Resume
from app.models.user import User, UserProfile
from app.schemas.portfolio import CoverLetterGenerateRequest, CoverLetterUpdateRequest
from app.services.ai_service import OpenRouterAIError, ai_service

router = APIRouter(prefix="/api/cover-letters", tags=["Cover Letter & Email Generator"])


@router.get("")
def list_cover_letters(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    items = (
        db.query(CoverLetter)
        .filter(CoverLetter.user_id == current_user.id)
        .order_by(CoverLetter.created_at.desc())
        .all()
    )
    return [
        {
            "id": c.id,
            "document_type": c.document_type,
            "target_job_title": c.target_job_title,
            "company_name": c.company_name,
            "tone": c.tone,
            "subject_line": c.subject_line,
            "content": c.content,
            "model_used": c.model_used,
            "is_ai_generated": c.is_ai_generated,
            "created_at": c.created_at,
            "updated_at": c.updated_at,
        }
        for c in items
    ]


@router.post("/generate", status_code=status.HTTP_201_CREATED)
async def generate_cover_letter(
    payload: CoverLetterGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    latest_resume = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .first()
    )

    skills = ", ".join((profile.technical_skills or [])[:8]) if profile and profile.technical_skills else "Python, SQL, Software Development"
    degree_info = f"{profile.degree or 'B.Tech'} in {profile.department or 'Engineering'} at {profile.college_university or 'University'}" if profile else "Engineering student"
    resume_snippet = latest_resume.extracted_text[:2500] if latest_resume else "No uploaded resume text; use profile details only."

    subject_line = f"Application for {payload.target_job_title} – {current_user.full_name}"
    if payload.document_type == "recruiter_outreach":
        subject_line = f"Connecting regarding {payload.target_job_title} opportunities at {payload.company_name}"
    elif payload.document_type == "follow_up_email":
        subject_line = f"Following up on {payload.target_job_title} application – {current_user.full_name}"

    content = (
        f"Dear Hiring Team at {payload.company_name},\n\n"
        f"I am writing to express my interest in the {payload.target_job_title} opportunity at {payload.company_name}. "
        f"As a {degree_info}, I have built hands-on experience with {skills}.\n\n"
        f"My academic and project background aligns closely with the technical foundations required for this role, "
        f"and I would welcome the opportunity to contribute to your engineering team while continuing to learn.\n\n"
        f"Thank you for your time and consideration.\n\n"
        f"Sincerely,\n{current_user.full_name}\n{current_user.email}"
    )
    model_used = "factual-template (OPENROUTER_API_KEY not configured)"
    is_ai = False

    if ai_service.is_configured:
        system_prompt = (
            "You are a professional career writing assistant. Draft a tailored, concise, factual document "
            "based ONLY on the candidate's true profile and resume facts. "
            "CRITICAL: NEVER invent companies, internships, awards, GPA, or skills the candidate did not provide. "
            "Return JSON with exact keys: {\"subject_line\": string, \"content\": string}"
        )
        user_prompt = (
            f"Document Type: {payload.document_type}\n"
            f"Tone: {payload.tone}\n"
            f"Target Job Title: {payload.target_job_title}\n"
            f"Company Name: {payload.company_name}\n"
            f"Job Description:\n{payload.job_description or 'Not provided'}\n\n"
            f"Candidate Name: {current_user.full_name}\n"
            f"Education: {degree_info}\n"
            f"Skills: {skills}\n"
            f"Resume Facts:\n{resume_snippet}"
        )
        try:
            ai_json, used_model, ai_flag = await ai_service.generate_json(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                required_keys=["content"],
            )
            model_used = used_model
            is_ai = ai_flag
            subject_line = str(ai_json.get("subject_line") or subject_line)
            content = str(ai_json.get("content") or content)
        except OpenRouterAIError as exc:
            model_used = f"factual-template ({exc})"
            is_ai = False

    doc = CoverLetter(
        user_id=current_user.id,
        document_type=payload.document_type,
        target_job_title=payload.target_job_title,
        company_name=payload.company_name,
        job_description=payload.job_description,
        tone=payload.tone,
        subject_line=subject_line,
        content=content,
        model_used=model_used,
        is_ai_generated=is_ai,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    return {
        "id": doc.id,
        "document_type": doc.document_type,
        "target_job_title": doc.target_job_title,
        "company_name": doc.company_name,
        "tone": doc.tone,
        "subject_line": doc.subject_line,
        "content": doc.content,
        "model_used": doc.model_used,
        "is_ai_generated": doc.is_ai_generated,
        "created_at": doc.created_at,
    }


@router.put("/{letter_id}")
def update_cover_letter(
    letter_id: int,
    payload: CoverLetterUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = db.query(CoverLetter).filter(CoverLetter.id == letter_id, CoverLetter.user_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    if payload.subject_line is not None:
        doc.subject_line = payload.subject_line
    doc.content = payload.content
    db.commit()
    db.refresh(doc)
    return {"id": doc.id, "subject_line": doc.subject_line, "content": doc.content, "updated_at": doc.updated_at}


@router.get("/{letter_id}/download")
def download_cover_letter(
    letter_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = db.query(CoverLetter).filter(CoverLetter.id == letter_id, CoverLetter.user_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    text = f"Subject: {doc.subject_line}\n\n{doc.content}" if doc.subject_line else doc.content
    return Response(
        content=text.encode("utf-8"),
        media_type="text/plain; charset=utf-8",
        headers={"Content-Disposition": f'attachment; filename="{doc.document_type}_{doc.company_name.replace(" ", "_")}.txt"'},
    )


@router.delete("/{letter_id}")
def delete_cover_letter(
    letter_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    doc = db.query(CoverLetter).filter(CoverLetter.id == letter_id, CoverLetter.user_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found.")
    db.delete(doc)
    db.commit()
    return {"message": "Document deleted."}
