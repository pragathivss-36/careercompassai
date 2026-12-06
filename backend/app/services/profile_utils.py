from typing import List
from sqlalchemy.orm import Session

from app.models.user import Skill, UserProfile, UserSkill
from app.services.matcher import normalize_skill


def compute_profile_completion(profile: UserProfile) -> int:
    checks = [
        bool(profile.full_name),
        bool(profile.phone_number),
        bool(profile.college_university),
        bool(profile.degree),
        bool(profile.department),
        bool(profile.graduation_year),
        bool(profile.current_academic_year),
        bool(profile.technical_skills and len(profile.technical_skills) > 0),
        bool(profile.soft_skills and len(profile.soft_skills) > 0),
        bool(profile.interests and len(profile.interests) > 0),
        bool(profile.career_goals and len(profile.career_goals.strip()) > 5),
        bool(profile.preferred_job_roles and len(profile.preferred_job_roles) > 0),
        bool(profile.preferred_job_locations and len(profile.preferred_job_locations) > 0),
        bool(profile.experience_level),
    ]
    return round((sum(1 for c in checks if c) / len(checks)) * 100)


def sync_user_skills(
    db: Session,
    user_id: int,
    technical_skills: List[str],
    soft_skills: List[str],
    source: str = "profile",
) -> None:
    """Keeps normalized skills & user_skills tables synchronized with profile/resume skills."""
    pairs = [(s, "technical") for s in (technical_skills or [])] + [
        (s, "soft") for s in (soft_skills or [])
    ]
    for raw_name, category in pairs:
        name = raw_name.strip()
        if not name:
            continue
        norm = normalize_skill(name)
        skill = db.query(Skill).filter(Skill.normalized_name == norm).first()
        if not skill:
            skill = Skill(name=name[:145], normalized_name=norm[:145], category=category)
            db.add(skill)
            db.flush()
        existing_link = (
            db.query(UserSkill)
            .filter(UserSkill.user_id == user_id, UserSkill.skill_id == skill.id)
            .first()
        )
        if not existing_link:
            db.add(
                UserSkill(
                    user_id=user_id,
                    skill_id=skill.id,
                    proficiency_level="intermediate",
                    source=source,
                )
            )
    db.commit()
