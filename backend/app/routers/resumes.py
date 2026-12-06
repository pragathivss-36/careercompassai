from pathlib import Path
from typing import List
from fastapi import APIRouter, Depends, File, HTTPException, Response, UploadFile, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.resume import Resume, ResumeAnalysis
from app.models.user import User, UserProfile
from app.schemas.resume import ResumeAnalysisResponse, ResumeAnalyzeRequest, ResumeResponse
from app.services.ai_service import OpenRouterAIError, ai_service
from app.services.matcher import compute_transparent_ats_score
from app.services.profile_utils import sync_user_skills
from app.services.resume_parser import (
    KNOWN_TECHNICAL_SKILLS,
    build_factual_improved_resume_docx,
    delete_private_resume_file,
    extract_resume_text,
    parse_resume_sections,
    save_private_resume_file,
)

router = APIRouter(prefix="/api/resumes", tags=["Resume Analyzer"])
settings = get_settings()

ALLOWED_EXTENSIONS = {".pdf", ".docx"}


@router.post("/upload", response_model=ResumeResponse, status_code=status.HTTP_201_CREATED)
async def upload_resume(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="Missing filename.")
    ext = Path(file.filename).suffix.lower()
    if ext not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Only PDF and DOCX resume files are supported.")

    file_bytes = await file.read()
    max_bytes = settings.MAX_RESUME_SIZE_MB * 1024 * 1024
    if len(file_bytes) == 0:
        raise HTTPException(status_code=400, detail="Uploaded file is empty.")
    if len(file_bytes) > max_bytes:
        raise HTTPException(status_code=400, detail=f"Resume exceeds {settings.MAX_RESUME_SIZE_MB}MB limit.")

    try:
        extracted_text = extract_resume_text(file_bytes, file.filename)
    except Exception as exc:
        raise HTTPException(status_code=400, detail=f"Could not parse resume file: {exc}") from exc

    if len(extracted_text.strip()) < 30:
        raise HTTPException(
            status_code=400,
            detail="Could not extract readable text from this file. If it is a scanned image PDF, please upload a text-based PDF or DOCX.",
        )

    stored_filename, storage_path = save_private_resume_file(file_bytes, file.filename)
    parsed = parse_resume_sections(extracted_text)

    resume = Resume(
        user_id=current_user.id,
        original_filename=file.filename[:250],
        stored_filename=stored_filename,
        storage_path=storage_path,
        mime_type=file.content_type or "application/octet-stream",
        file_size_bytes=len(file_bytes),
        extracted_text=extracted_text,
        parsed_sections=parsed,
        is_active=True,
    )
    db.add(resume)
    db.commit()
    db.refresh(resume)

    # Synchronize detected skills into normalized user_skills
    sync_user_skills(
        db,
        current_user.id,
        parsed.get("technical_skills", []),
        parsed.get("soft_skills", []),
        source="resume",
    )

    return ResumeResponse(
        id=resume.id,
        original_filename=resume.original_filename,
        mime_type=resume.mime_type,
        file_size_bytes=resume.file_size_bytes,
        parsed_sections=resume.parsed_sections,
        extracted_text_preview=resume.extracted_text[:600],
        created_at=resume.created_at,
    )


@router.get("", response_model=List[ResumeResponse])
def list_resumes(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    resumes = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .all()
    )
    return [
        ResumeResponse(
            id=r.id,
            original_filename=r.original_filename,
            mime_type=r.mime_type,
            file_size_bytes=r.file_size_bytes,
            parsed_sections=r.parsed_sections,
            extracted_text_preview=r.extracted_text[:600],
            created_at=r.created_at,
        )
        for r in resumes
    ]


@router.delete("/{resume_id}")
def delete_resume(resume_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    resume = db.query(Resume).filter(Resume.id == resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")
    delete_private_resume_file(resume.storage_path)
    db.delete(resume)
    db.commit()
    return {"message": "Resume securely deleted from storage and database."}


@router.post("/analyze", response_model=ResumeAnalysisResponse)
async def analyze_resume(
    payload: ResumeAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    resume = (
        db.query(Resume)
        .filter(Resume.id == payload.resume_id, Resume.user_id == current_user.id)
        .first()
    )
    if not resume:
        raise HTTPException(status_code=404, detail="Resume not found.")

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    target_role = payload.target_role or (
        (profile.preferred_job_roles[0] if profile and profile.preferred_job_roles else None)
    )

    ats_result = compute_transparent_ats_score(
        resume_text=resume.extracted_text,
        parsed_sections=resume.parsed_sections,
        target_role=target_role,
        target_jd=payload.target_job_description,
        known_skills=KNOWN_TECHNICAL_SKILLS,
    )

    missing_sections = []
    for sec in ["education", "skills", "projects", "experience", "certifications", "achievements"]:
        if not resume.parsed_sections.get(sec):
            missing_sections.append(sec.title())

    ai_model_used = "deterministic-fallback (OPENROUTER_API_KEY not configured)"
    is_ai_generated = False

    # Default factual fallback payload
    summary = (
        f"Resume parsed successfully ({resume.parsed_sections.get('word_count', 0)} words). "
        f"Detected {len(resume.parsed_sections.get('technical_skills', []))} technical skills and "
        f"{len(resume.parsed_sections.get('projects', []))} project lines."
    )
    strengths = [
        f"Identified technical skills: {', '.join(resume.parsed_sections.get('technical_skills', [])[:8]) or 'Basic skills listed'}.",
        "Contact email is present for recruiter outreach." if resume.parsed_sections.get("personal_details", {}).get("email") else "Clear document structure extracted.",
    ]
    weaknesses = [
        f"Missing or sparse sections: {', '.join(missing_sections)}." if missing_sections else "Quantified impact metrics (numbers, %, latency, users) can be strengthened.",
    ]
    recommendations = [
        "Use action verbs + measurable outcomes in each project and experience bullet.",
        "Align top skills section directly with your target job role keywords.",
    ]
    formatting_suggestions = [
        "Keep a clean single-column layout with standard section headings (Education, Skills, Projects, Experience).",
        "Avoid tables or graphics that older parsers can misread.",
    ]
    ats_notes = (
        "This assessment reflects structural and keyword best practices. It does not claim compatibility with every commercial ATS platform or guarantee interview selection."
    )
    improved_draft = resume.extracted_text
    missing_keywords = list(ats_result["missing_keywords"])

    if ai_service.is_configured:
        system_prompt = (
            "You are an expert technical career coach and ATS resume reviewer. "
            "Analyze the candidate's extracted resume text factually. "
            "NEVER invent degrees, companies, dates, metrics, or skills the candidate did not state. "
            "NEVER guarantee interview selection or universal ATS compatibility. "
            "Return JSON with exact keys: summary (string), strengths (array of strings), weaknesses (array of strings), "
            "missing_sections (array of strings), missing_keywords (array of strings), "
            "improvement_recommendations (array of strings), formatting_suggestions (array of strings), "
            "ats_compatibility_notes (string), improved_resume_draft (string - factual reorganization and wording polish preserving all true facts only)."
        )
        user_prompt = (
            f"Target Role: {target_role or 'General Software/Tech'}\n"
            f"Target Job Description:\n{payload.target_job_description or 'Not provided'}\n\n"
            f"Deterministic ATS Guidance Score: {ats_result['ats_score']}/100\n"
            f"Resume Text:\n{resume.extracted_text[:9000]}"
        )
        try:
            ai_json, model_used, is_ai = await ai_service.generate_json(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                required_keys=["summary", "strengths", "weaknesses", "improvement_recommendations"],
            )
            ai_model_used = model_used
            is_ai_generated = is_ai
            summary = str(ai_json.get("summary") or summary)
            strengths = [str(x) for x in (ai_json.get("strengths") or strengths)][:8]
            weaknesses = [str(x) for x in (ai_json.get("weaknesses") or weaknesses)][:8]
            missing_sections = [str(x) for x in (ai_json.get("missing_sections") or missing_sections)][:8]
            ai_missing_kw = [str(x) for x in (ai_json.get("missing_keywords") or [])]
            missing_keywords = list(dict.fromkeys(missing_keywords + ai_missing_kw))[:15]
            recommendations = [str(x) for x in (ai_json.get("improvement_recommendations") or recommendations)][:10]
            formatting_suggestions = [str(x) for x in (ai_json.get("formatting_suggestions") or formatting_suggestions)][:8]
            ats_notes = str(ai_json.get("ats_compatibility_notes") or ats_notes)
            if ai_json.get("improved_resume_draft"):
                improved_draft = str(ai_json["improved_resume_draft"])
        except OpenRouterAIError as exc:
            ai_model_used = f"deterministic-fallback ({exc})"
            is_ai_generated = False

    analysis = ResumeAnalysis(
        resume_id=resume.id,
        user_id=current_user.id,
        target_role=target_role,
        target_job_description=payload.target_job_description,
        ats_score=ats_result["ats_score"],
        ats_breakdown=ats_result["ats_breakdown"],
        score_methodology=ats_result["score_methodology"],
        summary=summary,
        strengths=strengths,
        weaknesses=weaknesses,
        missing_sections=missing_sections,
        technical_skills_found=resume.parsed_sections.get("technical_skills", []),
        soft_skills_found=resume.parsed_sections.get("soft_skills", []),
        missing_keywords=missing_keywords,
        improvement_recommendations=recommendations,
        formatting_suggestions=formatting_suggestions,
        ats_compatibility_notes=ats_notes,
        improved_resume_draft=improved_draft,
        ai_model_used=ai_model_used,
        is_ai_generated=is_ai_generated,
    )
    db.add(analysis)
    db.commit()
    db.refresh(analysis)
    return ResumeAnalysisResponse.model_validate(analysis)


@router.get("/{resume_id}/analyses", response_model=List[ResumeAnalysisResponse])
def get_resume_analyses(
    resume_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    analyses = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.resume_id == resume_id, ResumeAnalysis.user_id == current_user.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .all()
    )
    return [ResumeAnalysisResponse.model_validate(a) for a in analyses]


@router.get("/analyses/{analysis_id}/download")
def download_improved_resume(
    analysis_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    analysis = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.id == analysis_id, ResumeAnalysis.user_id == current_user.id)
        .first()
    )
    if not analysis:
        raise HTTPException(status_code=404, detail="Resume analysis not found.")

    resume = db.query(Resume).filter(Resume.id == analysis.resume_id, Resume.user_id == current_user.id).first()
    if not resume:
        raise HTTPException(status_code=404, detail="Source resume not found.")

    docx_bytes = build_factual_improved_resume_docx(
        candidate_name=current_user.full_name,
        extracted_text=resume.extracted_text,
        parsed_sections=resume.parsed_sections,
        improved_draft=analysis.improved_resume_draft or resume.extracted_text,
    )
    safe_name = Path(resume.original_filename).stem.replace(" ", "_")
    return Response(
        content=docx_bytes,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": f'attachment; filename="{safe_name}_improved_factual.docx"'},
    )
