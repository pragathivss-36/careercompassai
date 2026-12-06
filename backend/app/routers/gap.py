from typing import Any, Dict, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.resume import Resume
from app.models.user import User, UserProfile
from app.schemas.career import GapAnalysisRequest
from app.services.ai_service import OpenRouterAIError, ai_service
from app.services.career_catalog import find_career_template
from app.services.matcher import compute_skill_gap

router = APIRouter(prefix="/api/career-gap", tags=["Career Gap Detector"])


@router.post("/analyze")
async def analyze_career_gap(
    payload: GapAnalysisRequest,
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

    template = find_career_template(payload.target_role)
    required_skills = payload.custom_required_skills or template["required_skills"]
    nice_to_have = template.get("nice_to_have", [])

    gap = compute_skill_gap(user_skills, required_skills, nice_to_have)

    priority_items: List[Dict[str, Any]] = []
    for idx, skill in enumerate(gap["missing_skills"]):
        priority_items.append(
            {
                "skill": skill,
                "status": "missing",
                "priority": "High" if idx < 3 else "Medium",
                "target_level": 80,
                "current_level": 10,
            }
        )
    for skill in gap["existing_skills"]:
        priority_items.append(
            {
                "skill": skill,
                "status": "existing",
                "priority": "Maintain",
                "target_level": 85,
                "current_level": 75,
            }
        )
    for skill in gap["needs_improvement"]:
        priority_items.append(
            {
                "skill": skill,
                "status": "needs_improvement",
                "priority": "Low",
                "target_level": 75,
                "current_level": 40,
            }
        )

    strategy = (
        f"You currently cover {len(gap['existing_skills'])} of {len(required_skills)} core skills for {payload.target_role} "
        f"({gap['readiness_percentage']}% baseline readiness). Focus first on high-priority missing skills: "
        f"{', '.join(gap['missing_skills'][:4]) or 'None — refine advanced project depth'}."
    )
    suggested_projects = list(template.get("recommended_projects", []))
    model_used = "skill-taxonomy-matcher (OPENROUTER_API_KEY not configured)"
    is_ai = False

    if ai_service.is_configured:
        system_prompt = (
            "You are an AI career gap coach. Create a concise, actionable skill-improvement strategy and 3 practical portfolio projects "
            "to bridge the user's missing skills for their target role. Never fabricate credentials. "
            "Return JSON: {\"improvement_strategy\": string, \"suggested_projects\": [string], \"prioritized_missing_skills\": [{\"skill\": string, \"priority\": \"High\"|\"Medium\"|\"Low\", \"why_it_matters\": string}]}"
        )
        user_prompt = (
            f"Target Role: {payload.target_role}\n"
            f"Existing Skills: {gap['existing_skills']}\n"
            f"Missing Skills: {gap['missing_skills']}\n"
            f"Needs Improvement: {gap['needs_improvement']}\n"
            f"Academic Background: {profile.degree if profile else ''} {profile.department if profile else ''}"
        )
        try:
            ai_json, used_model, ai_flag = await ai_service.generate_json(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                required_keys=["improvement_strategy"],
            )
            model_used = used_model
            is_ai = ai_flag
            strategy = str(ai_json.get("improvement_strategy") or strategy)
            if ai_json.get("suggested_projects"):
                suggested_projects = [str(p) for p in ai_json["suggested_projects"]][:5]
            why_map = {
                str(item.get("skill", "")).lower(): item
                for item in (ai_json.get("prioritized_missing_skills") or [])
                if isinstance(item, dict)
            }
            for item in priority_items:
                match = why_map.get(item["skill"].lower())
                if match:
                    item["priority"] = match.get("priority", item["priority"])
                    item["why_it_matters"] = match.get("why_it_matters")
        except OpenRouterAIError as exc:
            model_used = f"skill-taxonomy-matcher ({exc})"
            is_ai = False

    return {
        "target_role": payload.target_role,
        "esco_onet_reference": template.get("esco_onet_reference"),
        "readiness_percentage": gap["readiness_percentage"],
        "existing_skills": gap["existing_skills"],
        "missing_skills": gap["missing_skills"],
        "needs_improvement": gap["needs_improvement"],
        "priority_breakdown": priority_items,
        "chart_data": [
            {"category": "Existing Skills", "count": len(gap["existing_skills"])},
            {"category": "Missing Skills", "count": len(gap["missing_skills"])},
            {"category": "Needs Improvement", "count": len(gap["needs_improvement"])},
        ],
        "recommended_resources": template.get("learning_resources", []),
        "suggested_projects": suggested_projects,
        "improvement_strategy": strategy,
        "ai_model_used": model_used,
        "is_ai_generated": is_ai,
    }
