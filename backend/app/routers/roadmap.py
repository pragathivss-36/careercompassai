from datetime import datetime, timezone
from typing import Any, Dict, List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.career import CareerRoadmap, LearningResource, RoadmapMilestone
from app.models.user import User, UserProfile
from app.schemas.career import CustomMilestoneCreateRequest, MilestoneUpdateRequest, RoadmapGenerateRequest
from app.services.ai_service import OpenRouterAIError, ai_service
from app.services.career_catalog import find_career_template
from app.services.matcher import compute_skill_gap

router = APIRouter(prefix="/api/roadmaps", tags=["Career Roadmap"])


def _serialize_roadmap(roadmap: CareerRoadmap, db: Session) -> Dict[str, Any]:
    milestones = (
        db.query(RoadmapMilestone)
        .filter(RoadmapMilestone.roadmap_id == roadmap.id)
        .order_by(RoadmapMilestone.phase_number.asc(), RoadmapMilestone.id.asc())
        .all()
    )
    total = len(milestones)
    completed = sum(1 for m in milestones if m.is_completed)
    progress_pct = round((completed / max(1, total)) * 100, 1) if total else 0.0

    serialized_milestones = []
    for m in milestones:
        resources = db.query(LearningResource).filter(LearningResource.milestone_id == m.id).all()
        serialized_milestones.append(
            {
                "id": m.id,
                "phase_number": m.phase_number,
                "phase_title": m.phase_title,
                "title": m.title,
                "description": m.description,
                "skills_covered": m.skills_covered or [],
                "recommended_projects": m.recommended_projects or [],
                "estimated_hours": m.estimated_hours,
                "week_label": m.week_label,
                "is_completed": m.is_completed,
                "is_custom": m.is_custom,
                "completed_at": m.completed_at,
                "notes": m.notes,
                "resources": [
                    {
                        "id": r.id,
                        "title": r.title,
                        "provider": r.provider,
                        "url": r.url,
                        "resource_type": r.resource_type,
                        "is_verified": r.is_verified,
                    }
                    for r in resources
                ],
            }
        )

    return {
        "id": roadmap.id,
        "target_role": roadmap.target_role,
        "experience_level": roadmap.experience_level,
        "weekly_hours": roadmap.weekly_hours,
        "estimated_total_weeks": roadmap.estimated_total_weeks,
        "overview": roadmap.overview,
        "esco_onet_alignment": roadmap.esco_onet_alignment,
        "phases": roadmap.phases or [],
        "progress_percentage": progress_pct,
        "completed_milestones": completed,
        "total_milestones": total,
        "ai_model_used": roadmap.ai_model_used,
        "is_ai_generated": roadmap.is_ai_generated,
        "created_at": roadmap.created_at,
        "milestones": serialized_milestones,
    }


@router.get("")
def list_roadmaps(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    roadmaps = (
        db.query(CareerRoadmap)
        .filter(CareerRoadmap.user_id == current_user.id)
        .order_by(CareerRoadmap.created_at.desc())
        .all()
    )
    return [_serialize_roadmap(r, db) for r in roadmaps]


@router.post("/generate", status_code=status.HTTP_201_CREATED)
async def generate_roadmap(
    payload: RoadmapGenerateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    exp_level = payload.experience_level or (profile.experience_level if profile else "Fresher / Student")
    user_skills = list(profile.technical_skills or []) if profile else []

    template = find_career_template(payload.target_role)
    gap = compute_skill_gap(user_skills, template["required_skills"], template.get("nice_to_have", []))
    missing_or_all = gap["missing_skills"] or template["required_skills"]

    default_phases = [
        {
            "phase_number": 1,
            "phase_title": "Phase 1: Core Foundations & Tooling",
            "duration_weeks": 4,
            "milestones": [
                {
                    "title": f"Master Core Skills: {', '.join(missing_or_all[:3])}",
                    "description": "Build solid syntax, fundamentals, and daily problem-solving fluency using official documentation.",
                    "skills_covered": missing_or_all[:3],
                    "recommended_projects": [f"Mini CLI/API project using {missing_or_all[0]}"],
                    "estimated_hours": payload.weekly_hours * 2,
                    "week_label": "Weeks 1-2",
                },
                {
                    "title": "Version Control, Testing & Structured Documentation",
                    "description": "Practice clean Git workflows, unit testing, and writing reproducible README documentation.",
                    "skills_covered": ["Git", "Testing", "Documentation"],
                    "recommended_projects": ["Publish 2 documented repositories on GitHub"],
                    "estimated_hours": payload.weekly_hours * 2,
                    "week_label": "Weeks 3-4",
                },
            ],
        },
        {
            "phase_number": 2,
            "phase_title": "Phase 2: Applied Engineering & Real Projects",
            "duration_weeks": 5,
            "milestones": [
                {
                    "title": f"Build Applied Project for {payload.target_role}",
                    "description": template["recommended_projects"][0] if template["recommended_projects"] else "Build an end-to-end capstone project.",
                    "skills_covered": template["required_skills"][:5],
                    "recommended_projects": template["recommended_projects"][:2],
                    "estimated_hours": payload.weekly_hours * 3,
                    "week_label": "Weeks 5-7",
                },
                {
                    "title": f"Deepen Specialized Skills: {', '.join(missing_or_all[3:6] or template['required_skills'][3:6])}",
                    "description": "Bridge remaining skill gaps and integrate automated evaluation/checks.",
                    "skills_covered": missing_or_all[3:6] or template["required_skills"][3:6],
                    "recommended_projects": ["Add metrics, logging, or deployment to your capstone"],
                    "estimated_hours": payload.weekly_hours * 2,
                    "week_label": "Weeks 8-9",
                },
            ],
        },
        {
            "phase_number": 3,
            "phase_title": "Phase 3: Portfolio Polish & Interview Readiness",
            "duration_weeks": 3,
            "milestones": [
                {
                    "title": "ATS Resume Alignment & GitHub Portfolio Audit",
                    "description": "Align project bullets with measurable impact and audit GitHub READMEs.",
                    "skills_covered": ["Communication", "Portfolio Presentation"],
                    "recommended_projects": ["Complete portfolio review and 2 mock interviews"],
                    "estimated_hours": payload.weekly_hours * 2,
                    "week_label": "Weeks 10-11",
                },
                {
                    "title": "Targeted Mock Interviews & Role Applications",
                    "description": "Practice technical & behavioral rounds tailored to target role descriptions.",
                    "skills_covered": ["Problem Solving", "Interview Communication"],
                    "recommended_projects": ["Complete 3 mock interview sessions in CareerCompass AI"],
                    "estimated_hours": payload.weekly_hours,
                    "week_label": "Week 12",
                },
            ],
        },
    ]

    overview = (
        f"Personalized {payload.target_role} roadmap tailored to {exp_level} at {payload.weekly_hours} hrs/week. "
        f"Bridges missing skills ({', '.join(gap['missing_skills']) or 'advanced specialization'}) with hands-on projects."
    )
    esco_align = template.get("esco_onet_reference")
    phases_data = default_phases
    estimated_total_weeks = 12
    model_used = "curriculum-planner (OPENROUTER_API_KEY not configured)"
    is_ai = False

    if ai_service.is_configured:
        system_prompt = (
            "You are an expert curriculum architect. Build a structured 3-phase career learning roadmap aligned with ESCO/O*NET competencies. "
            "CRITICAL: Never invent course URLs or claim paid courses are free. Only reference topics, projects, and milestones. "
            "Return JSON: {\"overview\": string, \"estimated_total_weeks\": integer, \"phases\": [{\"phase_number\": integer, \"phase_title\": string, \"duration_weeks\": integer, \"milestones\": [{\"title\": string, \"description\": string, \"skills_covered\": [string], \"recommended_projects\": [string], \"estimated_hours\": integer, \"week_label\": string}]}]}"
        )
        user_prompt = (
            f"Target Role: {payload.target_role}\n"
            f"Experience Level: {exp_level}\n"
            f"Available Weekly Learning Time: {payload.weekly_hours} hours/week\n"
            f"Current Skills: {user_skills}\n"
            f"Missing Skills Identified: {gap['missing_skills']}\n"
            f"Education: {profile.degree if profile else ''} {profile.department if profile else ''}"
        )
        try:
            ai_json, used_model, ai_flag = await ai_service.generate_json(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                required_keys=["overview", "phases"],
                max_tokens=2800,
            )
            if isinstance(ai_json.get("phases"), list) and len(ai_json["phases"]) >= 1:
                phases_data = ai_json["phases"]
                overview = str(ai_json.get("overview") or overview)
                estimated_total_weeks = int(ai_json.get("estimated_total_weeks") or 12)
                model_used = used_model
                is_ai = ai_flag
        except OpenRouterAIError as exc:
            model_used = f"curriculum-planner ({exc})"
            is_ai = False

    # Deactivate older active roadmaps
    db.query(CareerRoadmap).filter(CareerRoadmap.user_id == current_user.id).update({"is_active": False})

    roadmap = CareerRoadmap(
        user_id=current_user.id,
        target_role=payload.target_role,
        experience_level=exp_level,
        weekly_hours=payload.weekly_hours,
        estimated_total_weeks=estimated_total_weeks,
        overview=overview,
        esco_onet_alignment=esco_align,
        phases=phases_data,
        is_active=True,
        ai_model_used=model_used,
        is_ai_generated=is_ai,
    )
    db.add(roadmap)
    db.flush()

    verified_resources = template.get("learning_resources", [])
    for p_idx, phase in enumerate(phases_data, start=1):
        p_num = int(phase.get("phase_number") or p_idx)
        p_title = str(phase.get("phase_title") or f"Phase {p_num}")
        for m in phase.get("milestones", []):
            milestone = RoadmapMilestone(
                roadmap_id=roadmap.id,
                user_id=current_user.id,
                phase_number=p_num,
                phase_title=p_title[:195],
                title=str(m.get("title") or "Learning Milestone")[:250],
                description=str(m.get("description") or ""),
                skills_covered=[str(s) for s in (m.get("skills_covered") or [])],
                recommended_projects=[str(p) for p in (m.get("recommended_projects") or [])],
                estimated_hours=int(m.get("estimated_hours") or 10),
                week_label=str(m.get("week_label") or f"Phase {p_num}"),
            )
            db.add(milestone)
            db.flush()

            # Attach verified official documentation links from catalog (never invented URLs)
            if p_idx <= len(verified_resources):
                res = verified_resources[(p_idx - 1) % len(verified_resources)]
                db.add(
                    LearningResource(
                        milestone_id=milestone.id,
                        career_title=payload.target_role,
                        title=res["title"],
                        provider=res["provider"],
                        url=res["url"],
                        resource_type=res.get("type", "documentation"),
                        is_verified=True,
                        is_free_verified=False,
                    )
                )

    db.commit()
    db.refresh(roadmap)
    return _serialize_roadmap(roadmap, db)


@router.patch("/milestones/{milestone_id}")
def update_milestone(
    milestone_id: int,
    payload: MilestoneUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    milestone = (
        db.query(RoadmapMilestone)
        .filter(RoadmapMilestone.id == milestone_id, RoadmapMilestone.user_id == current_user.id)
        .first()
    )
    if not milestone:
        raise HTTPException(status_code=404, detail="Milestone not found.")

    if payload.is_completed is not None:
        milestone.is_completed = payload.is_completed
        milestone.completed_at = datetime.now(timezone.utc) if payload.is_completed else None
    if payload.notes is not None:
        milestone.notes = payload.notes
    if payload.title is not None:
        milestone.title = payload.title

    db.commit()
    db.refresh(milestone)
    return {
        "id": milestone.id,
        "is_completed": milestone.is_completed,
        "completed_at": milestone.completed_at,
        "notes": milestone.notes,
        "title": milestone.title,
    }


@router.post("/milestones/custom", status_code=status.HTTP_201_CREATED)
def add_custom_milestone(
    payload: CustomMilestoneCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    roadmap = (
        db.query(CareerRoadmap)
        .filter(CareerRoadmap.id == payload.roadmap_id, CareerRoadmap.user_id == current_user.id)
        .first()
    )
    if not roadmap:
        raise HTTPException(status_code=404, detail="Roadmap not found.")

    milestone = RoadmapMilestone(
        roadmap_id=roadmap.id,
        user_id=current_user.id,
        phase_number=payload.phase_number,
        phase_title=payload.phase_title,
        title=payload.title,
        description=payload.description,
        skills_covered=payload.skills_covered,
        recommended_projects=[],
        estimated_hours=payload.estimated_hours,
        week_label=payload.week_label or "Personal Milestone",
        is_custom=True,
    )
    db.add(milestone)
    db.commit()
    db.refresh(milestone)
    return {
        "id": milestone.id,
        "roadmap_id": milestone.roadmap_id,
        "title": milestone.title,
        "phase_number": milestone.phase_number,
        "phase_title": milestone.phase_title,
        "is_custom": milestone.is_custom,
        "is_completed": milestone.is_completed,
    }
