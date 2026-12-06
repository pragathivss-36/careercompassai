from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.user import User, UserProfile
from app.schemas.profile import ProfileResponse, ProfileUpdateRequest
from app.services.profile_utils import compute_profile_completion, sync_user_skills

router = APIRouter(prefix="/api/profile", tags=["User Profile"])


def _ensure_profile(db: Session, user: User) -> UserProfile:
    profile = db.query(UserProfile).filter(UserProfile.user_id == user.id).first()
    if not profile:
        profile = UserProfile(
            user_id=user.id,
            full_name=user.full_name,
            email=user.email,
            technical_skills=[],
            soft_skills=[],
            interests=[],
            preferred_job_roles=[],
            preferred_job_locations=[],
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
    return profile


def _to_response(profile: UserProfile, user: User) -> ProfileResponse:
    return ProfileResponse(
        id=profile.id,
        user_id=profile.user_id,
        full_name=profile.full_name,
        email=profile.email,
        phone_number=profile.phone_number,
        college_university=profile.college_university,
        degree=profile.degree,
        department=profile.department,
        graduation_year=profile.graduation_year,
        current_academic_year=profile.current_academic_year,
        cgpa=profile.cgpa,
        technical_skills=profile.technical_skills or [],
        soft_skills=profile.soft_skills or [],
        interests=profile.interests or [],
        career_goals=profile.career_goals,
        preferred_job_roles=profile.preferred_job_roles or [],
        preferred_job_locations=profile.preferred_job_locations or [],
        experience_level=profile.experience_level,
        github_username=profile.github_username,
        linkedin_url=profile.linkedin_url,
        weekly_learning_hours=profile.weekly_learning_hours,
        profile_completion=compute_profile_completion(profile),
        onboarding_completed=user.onboarding_completed,
        preferred_language=user.preferred_language,
        updated_at=profile.updated_at,
    )


@router.get("", response_model=ProfileResponse)
def get_profile(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = _ensure_profile(db, current_user)
    return _to_response(profile, current_user)


@router.put("", response_model=ProfileResponse)
def update_profile(
    payload: ProfileUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = _ensure_profile(db, current_user)
    data = payload.model_dump(exclude_unset=True)

    complete_onboarding = data.pop("complete_onboarding", None)
    preferred_language = data.pop("preferred_language", None)

    for key, value in data.items():
        setattr(profile, key, value)

    if "full_name" in data and data["full_name"]:
        current_user.full_name = data["full_name"]

    if preferred_language is not None:
        if preferred_language not in ("en", "hi", "te"):
            raise HTTPException(status_code=400, detail="Supported languages are 'en', 'hi', and 'te'.")
        current_user.preferred_language = preferred_language

    if complete_onboarding is True:
        current_user.onboarding_completed = True

    db.commit()
    db.refresh(profile)
    db.refresh(current_user)

    sync_user_skills(
        db,
        current_user.id,
        profile.technical_skills or [],
        profile.soft_skills or [],
        source="profile",
    )

    return _to_response(profile, current_user)
