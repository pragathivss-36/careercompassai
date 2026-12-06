from typing import List, Optional
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.career import CareerRecommendation
from app.models.resume import Resume
from app.models.user import User, UserProfile
from app.schemas.career import CareerRecommendationResponse, CareerRecommendRequest
from app.services.ai_service import OpenRouterAIError, ai_service
from app.services.career_catalog import CAREER_CATALOG, CAREER_CATEGORIES
from app.services.matcher import normalize_skill_list

router = APIRouter(prefix="/api/career", tags=["Career Discovery"])


@router.get("/catalog")
def explore_career_catalog(category: Optional[str] = Query(None)):
    items = CAREER_CATALOG
    if category and category != "All":
        items = [c for c in CAREER_CATALOG if c["category"].lower() == category.lower()]
    return {"categories": CAREER_CATEGORIES, "careers": items}


@router.get("/recommendations", response_model=List[CareerRecommendationResponse])
def list_recommendations(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    recs = (
        db.query(CareerRecommendation)
        .filter(CareerRecommendation.user_id == current_user.id)
        .order_by(CareerRecommendation.match_score.desc(), CareerRecommendation.created_at.desc())
        .all()
    )
    return [CareerRecommendationResponse.model_validate(r) for r in recs]


@router.post("/recommendations/generate", response_model=List[CareerRecommendationResponse])
async def generate_recommendations(
    payload: CareerRecommendRequest,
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

    user_skills = list(profile.technical_skills or []) if profile else []
    if latest_resume:
        user_skills.extend(latest_resume.parsed_sections.get("technical_skills", []))
    user_soft = list(profile.soft_skills or []) if profile else []
    interests = payload.focus_interests or (list(profile.interests or []) if profile else [])
    user_norm = normalize_skill_list(user_skills + user_soft)

    # Compute transparent baseline scores across catalog
    scored_catalog = []
    for item in CAREER_CATALOG:
        if payload.preferred_category and payload.preferred_category != "All":
            if item["category"].lower() != payload.preferred_category.lower():
                continue
        req = item["required_skills"]
        matched = [s for s in req if s.lower() in user_norm or any(s.lower() in k for k in user_norm)]
        missing = [s for s in req if s not in matched]
        interest_bonus = 12 if any(i.lower() in item["category"].lower() or i.lower() in item["career_title"].lower() for i in interests) else 0
        score = min(98.0, round((len(matched) / max(1, len(req))) * 82.0 + interest_bonus + 6.0, 1))
        scored_catalog.append((score, item, matched, missing))

    scored_catalog.sort(key=lambda x: x[0], reverse=True)
    top_items = scored_catalog[:5]

    ai_reasons = {}
    model_used = "catalog-matching (OPENROUTER_API_KEY not configured)"
    is_ai = False

    if ai_service.is_configured:
        system_prompt = (
            "You are an academic & industry career advisor. Given a student's profile and candidate career paths, "
            "provide personalized, explainable reasoning for why each path fits or what they should focus on. "
            "Never guarantee placements or salaries. "
            "Return JSON: {\"recommendations\": [{\"career_title\": string, \"recommendation_reason\": string, \"recommended_projects\": [string]}]}"
        )
        user_prompt = (
            f"Student Profile:\n"
            f"- Degree/Dept: {profile.degree if profile else ''} {profile.department if profile else ''}\n"
            f"- Technical Skills: {list(set(user_skills))}\n"
            f"- Soft Skills: {user_soft}\n"
            f"- Interests: {interests}\n"
            f"- Career Goals: {profile.career_goals if profile else ''}\n"
            f"Candidate Careers: {[x[1]['career_title'] for x in top_items]}"
        )
        try:
            ai_json, used_model, ai_flag = await ai_service.generate_json(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                required_keys=["recommendations"],
            )
            model_used = used_model
            is_ai = ai_flag
            for rec in ai_json.get("recommendations", []):
                if isinstance(rec, dict) and rec.get("career_title"):
                    ai_reasons[rec["career_title"].lower()] = rec
        except OpenRouterAIError as exc:
            model_used = f"catalog-matching ({exc})"
            is_ai = False

    # Replace previous recommendations for clean snapshot
    db.query(CareerRecommendation).filter(CareerRecommendation.user_id == current_user.id).delete()

    saved_recs: List[CareerRecommendation] = []
    for score, item, matched, missing in top_items:
        ai_override = ai_reasons.get(item["career_title"].lower(), {})
        reason = ai_override.get("recommendation_reason") or (
            f"Matches {len(matched)} of {len(item['required_skills'])} core skills ({', '.join(matched) or 'foundational profile'}) "
            f"and aligns with your academic background and interests."
        )
        projects = ai_override.get("recommended_projects") or item["recommended_projects"]
        rec = CareerRecommendation(
            user_id=current_user.id,
            career_title=item["career_title"],
            category=item["category"],
            description=item["description"],
            required_skills=item["required_skills"],
            missing_skills=missing,
            educational_requirements=item["educational_requirements"],
            recommended_projects=projects,
            learning_resources=item["learning_resources"],
            recommendation_reason=reason,
            match_score=score,
            esco_onet_reference=item["esco_onet_reference"],
            ai_model_used=model_used,
            is_ai_generated=is_ai,
        )
        db.add(rec)
        saved_recs.append(rec)

    db.commit()
    for r in saved_recs:
        db.refresh(r)

    return [CareerRecommendationResponse.model_validate(r) for r in saved_recs]
