from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.jobs import JobListing, JobMatch, SavedJob
from app.models.resume import Resume
from app.models.user import User, UserProfile
from app.schemas.jobs import JobMatchRequest
from app.services.ai_service import OpenRouterAIError, ai_service
from app.services.job_feed import ensure_demo_jobs_seeded, fetch_public_job_feeds
from app.services.matcher import compute_job_match, extract_keywords_from_jd
from app.services.resume_parser import KNOWN_TECHNICAL_SKILLS

router = APIRouter(prefix="/api/jobs", tags=["Job Discovery & Matching"])


def _serialize_job(job: JobListing, saved_ids: set, user_skills: List[str], resume_text: str, exp_level: str):
    match_pct, matching, missing, _, _ = compute_job_match(
        user_skills=user_skills,
        resume_text=resume_text,
        job_required_skills=job.required_skills or [],
        job_description=job.description,
        user_experience_level=exp_level,
    )
    return {
        "id": job.id,
        "title": job.title,
        "company": job.company,
        "location": job.location,
        "job_type": job.job_type,
        "experience_level": job.experience_level,
        "required_skills": job.required_skills or [],
        "eligibility": job.eligibility,
        "description": job.description,
        "source": job.source,
        "is_demo": job.is_demo,
        "published_at": job.published_at,
        "application_url": job.application_url,
        "is_saved": job.id in saved_ids,
        "personalized_match_pct": match_pct,
        "matching_skills": matching,
        "missing_skills": missing,
    }


@router.get("")
def list_jobs(
    q: Optional[str] = Query(None),
    location: Optional[str] = Query(None),
    job_type: Optional[str] = Query(None),
    experience_level: Optional[str] = Query(None),
    skill: Optional[str] = Query(None),
    recommended_only: bool = Query(False),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ensure_demo_jobs_seeded(db)

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    latest_resume = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .first()
    )
    user_skills = list(profile.technical_skills or []) if profile else []
    if latest_resume:
        user_skills.extend(latest_resume.parsed_sections.get("technical_skills", []))
    user_skills = list(dict.fromkeys(user_skills))
    resume_text = latest_resume.extracted_text if latest_resume else ""
    exp_level = profile.experience_level if profile else "Fresher / Student"

    saved_ids = {s.job_listing_id for s in db.query(SavedJob).filter(SavedJob.user_id == current_user.id).all()}

    jobs = db.query(JobListing).order_by(JobListing.is_demo.asc(), JobListing.published_at.desc()).all()
    results = []
    for job in jobs:
        if q:
            ql = q.lower()
            if ql not in job.title.lower() and ql not in job.company.lower() and ql not in job.description.lower():
                continue
        if location and location.lower() not in job.location.lower():
            continue
        if job_type and job_type != "all" and job.job_type.lower() != job_type.lower():
            continue
        if experience_level and experience_level != "all" and experience_level.lower() not in job.experience_level.lower():
            continue
        if skill:
            sl = skill.lower()
            if not any(sl in str(rs).lower() for rs in (job.required_skills or [])) and sl not in job.description.lower():
                continue

        serialized = _serialize_job(job, saved_ids, user_skills, resume_text, exp_level)
        if recommended_only and serialized["personalized_match_pct"] < 25:
            continue
        results.append(serialized)

    if recommended_only:
        results.sort(key=lambda x: x["personalized_match_pct"], reverse=True)

    return {"jobs": results, "total": len(results)}


@router.post("/refresh")
async def refresh_live_feeds(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    ensure_demo_jobs_seeded(db)
    summary = await fetch_public_job_feeds(db)
    return {
        "message": f"Fetched {summary['added']} new listings from permitted public feeds.",
        "added": summary["added"],
        "errors": summary["errors"],
    }


@router.post("/{job_id}/save")
def toggle_save_job(job_id: int, current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    job = db.query(JobListing).filter(JobListing.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job listing not found.")
    existing = (
        db.query(SavedJob)
        .filter(SavedJob.user_id == current_user.id, SavedJob.job_listing_id == job_id)
        .first()
    )
    if existing:
        db.delete(existing)
        db.commit()
        return {"saved": False, "message": "Removed from saved jobs."}
    db.add(SavedJob(user_id=current_user.id, job_listing_id=job_id))
    db.commit()
    return {"saved": True, "message": "Job saved to your list."}


@router.post("/match", status_code=status.HTTP_201_CREATED)
async def analyze_job_match(
    payload: JobMatchRequest,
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

    user_skills: List[str] = []
    if profile:
        user_skills.extend(profile.technical_skills or [])
        user_skills.extend(profile.soft_skills or [])
    if latest_resume:
        user_skills.extend(latest_resume.parsed_sections.get("technical_skills", []))
    user_skills = list(dict.fromkeys(user_skills))

    resume_text = latest_resume.extracted_text if latest_resume else ""
    exp_level = profile.experience_level if profile else "Fresher / Student"

    extracted_req_skills = extract_keywords_from_jd(payload.job_description, KNOWN_TECHNICAL_SKILLS)
    if not extracted_req_skills:
        extracted_req_skills = ["Communication", "Problem Solving"]

    match_pct, matching, missing, eligibility_obs, criteria = compute_job_match(
        user_skills=user_skills,
        resume_text=resume_text,
        job_required_skills=extracted_req_skills,
        job_description=payload.job_description,
        user_experience_level=exp_level,
    )

    suggestions = [
        f"Build or highlight a project demonstrating {', '.join(missing[:3])}." if missing else "Tailor your resume summary with exact terminology from this JD.",
        "Quantify technical outcomes in your project bullets before submitting.",
    ]
    model_used = "deterministic-jd-matcher (OPENROUTER_API_KEY not configured)"

    if ai_service.is_configured:
        system_prompt = (
            "You are a transparent career matching analyst. Compare the candidate's profile/resume against the job description. "
            "Never guarantee selection. Return JSON: {\"eligibility_observations\": string, \"improvement_suggestions\": [string]}"
        )
        user_prompt = (
            f"Target Job Title: {payload.target_title}\n"
            f"Candidate Skills: {user_skills}\nExperience Level: {exp_level}\n"
            f"Matched Skills: {matching}\nMissing Skills: {missing}\n"
            f"Job Description:\n{payload.job_description[:4500]}"
        )
        try:
            ai_json, used_model, _ = await ai_service.generate_json(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                required_keys=["improvement_suggestions"],
            )
            model_used = used_model
            if ai_json.get("eligibility_observations"):
                eligibility_obs = str(ai_json["eligibility_observations"])
            if ai_json.get("improvement_suggestions"):
                suggestions = [str(s) for s in ai_json["improvement_suggestions"]][:6]
        except OpenRouterAIError as exc:
            model_used = f"deterministic-jd-matcher ({exc})"

    match_record = JobMatch(
        user_id=current_user.id,
        job_listing_id=payload.job_listing_id,
        target_title=payload.target_title,
        job_description_input=payload.job_description,
        match_percentage=match_pct,
        matching_skills=matching,
        missing_skills=missing,
        eligibility_observations=eligibility_obs,
        improvement_suggestions=suggestions,
        matching_criteria_explanation=criteria,
        ai_model_used=model_used,
    )
    db.add(match_record)
    db.commit()
    db.refresh(match_record)

    return {
        "id": match_record.id,
        "target_title": match_record.target_title,
        "match_percentage": match_record.match_percentage,
        "matching_skills": match_record.matching_skills,
        "missing_skills": match_record.missing_skills,
        "eligibility_observations": match_record.eligibility_observations,
        "improvement_suggestions": match_record.improvement_suggestions,
        "matching_criteria_explanation": match_record.matching_criteria_explanation,
        "ai_model_used": match_record.ai_model_used,
        "created_at": match_record.created_at,
    }


@router.get("/matches")
def list_job_matches(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    matches = (
        db.query(JobMatch)
        .filter(JobMatch.user_id == current_user.id)
        .order_by(JobMatch.created_at.desc())
        .limit(15)
        .all()
    )
    return [
        {
            "id": m.id,
            "target_title": m.target_title,
            "match_percentage": m.match_percentage,
            "matching_skills": m.matching_skills,
            "missing_skills": m.missing_skills,
            "eligibility_observations": m.eligibility_observations,
            "improvement_suggestions": m.improvement_suggestions,
            "matching_criteria_explanation": m.matching_criteria_explanation,
            "created_at": m.created_at,
        }
        for m in matches
    ]
