from typing import Any, Dict, List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.career import CareerRecommendation, CareerRoadmap, RoadmapMilestone
from app.models.chat import AIConversation
from app.models.interview import MockInterview
from app.models.jobs import JobApplication
from app.models.notifications import Notification
from app.models.portfolio import CoverLetter, GitHubAnalysis
from app.models.resume import Resume, ResumeAnalysis
from app.models.user import User, UserProfile
from app.services.profile_utils import compute_profile_completion

router = APIRouter(prefix="/api/dashboard", tags=["Progress Dashboard"])


@router.get("")
def get_dashboard_summary(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    profile_completion = compute_profile_completion(profile) if profile else 0

    latest_resume = (
        db.query(Resume)
        .filter(Resume.user_id == current_user.id)
        .order_by(Resume.created_at.desc())
        .first()
    )
    latest_analysis = (
        db.query(ResumeAnalysis)
        .filter(ResumeAnalysis.user_id == current_user.id)
        .order_by(ResumeAnalysis.created_at.desc())
        .first()
    )
    active_roadmap = (
        db.query(CareerRoadmap)
        .filter(CareerRoadmap.user_id == current_user.id, CareerRoadmap.is_active.is_(True))
        .first()
    )
    milestones: List[RoadmapMilestone] = []
    if active_roadmap:
        milestones = (
            db.query(RoadmapMilestone)
            .filter(RoadmapMilestone.roadmap_id == active_roadmap.id)
            .all()
        )
    completed_milestones = sum(1 for m in milestones if m.is_completed)
    total_milestones = len(milestones)
    roadmap_completion = round((completed_milestones / max(1, total_milestones)) * 100, 1) if total_milestones else 0.0

    applications = (
        db.query(JobApplication)
        .filter(JobApplication.user_id == current_user.id)
        .order_by(JobApplication.application_date.desc())
        .all()
    )
    status_counts: Dict[str, int] = {
        "Saved": 0,
        "Applied": 0,
        "Assessment": 0,
        "Interview": 0,
        "Selected": 0,
        "Rejected": 0,
    }
    upcoming_interviews: List[Dict[str, Any]] = []
    for app_item in applications:
        status_counts[app_item.status] = status_counts.get(app_item.status, 0) + 1
        if app_item.interview_date or app_item.status == "Interview":
            upcoming_interviews.append(
                {
                    "id": app_item.id,
                    "company": app_item.company,
                    "position": app_item.position,
                    "interview_date": app_item.interview_date,
                    "status": app_item.status,
                }
            )

    interviews = (
        db.query(MockInterview)
        .filter(MockInterview.user_id == current_user.id)
        .order_by(MockInterview.created_at.asc())
        .all()
    )
    interview_trend = [
        {
            "session": f"#{idx + 1} {iv.target_role[:14]}",
            "score": round(iv.average_score or 0, 1),
        }
        for idx, iv in enumerate(interviews)
        if iv.average_score is not None
    ]

    recommendations = (
        db.query(CareerRecommendation)
        .filter(CareerRecommendation.user_id == current_user.id)
        .order_by(CareerRecommendation.match_score.desc())
        .limit(3)
        .all()
    )

    latest_github = (
        db.query(GitHubAnalysis)
        .filter(GitHubAnalysis.user_id == current_user.id)
        .order_by(GitHubAnalysis.created_at.desc())
        .first()
    )
    unread_notifications = (
        db.query(Notification)
        .filter(Notification.user_id == current_user.id, Notification.is_read.is_(False))
        .count()
    )

    # Real recent activities derived from user's database records
    recent_activities: List[Dict[str, Any]] = []
    if latest_analysis:
        recent_activities.append(
            {
                "type": "resume",
                "title": f"Resume analyzed (ATS Guidance: {latest_analysis.ats_score}/100)",
                "timestamp": latest_analysis.created_at,
                "href": "/resume-analyzer",
            }
        )
    if active_roadmap:
        recent_activities.append(
            {
                "type": "roadmap",
                "title": f"Roadmap active for {active_roadmap.target_role} ({roadmap_completion}% complete)",
                "timestamp": active_roadmap.updated_at,
                "href": "/roadmap",
            }
        )
    if applications:
        recent_activities.append(
            {
                "type": "application",
                "title": f"Application tracked: {applications[0].position} at {applications[0].company}",
                "timestamp": applications[0].created_at,
                "href": "/applications",
            }
        )
    if interviews:
        last_iv = interviews[-1]
        recent_activities.append(
            {
                "type": "interview",
                "title": f"Mock interview ({last_iv.target_role} - {last_iv.difficulty})",
                "timestamp": last_iv.created_at,
                "href": "/mock-interview",
            }
        )
    if latest_github:
        recent_activities.append(
            {
                "type": "github",
                "title": f"GitHub analyzed: @{latest_github.github_username} (Score: {latest_github.portfolio_score})",
                "timestamp": latest_github.created_at,
                "href": "/github-analyzer",
            }
        )
    recent_activities.sort(key=lambda x: x["timestamp"], reverse=True)

    # Dynamic next actions based on actual user state
    next_actions: List[Dict[str, str]] = []
    if profile_completion < 80:
        next_actions.append({"title": "Complete your profile skills & career goals", "href": "/settings", "priority": "High"})
    if not latest_resume:
        next_actions.append({"title": "Upload your PDF/DOCX resume for ATS analysis", "href": "/resume-analyzer", "priority": "High"})
    if not recommendations:
        next_actions.append({"title": "Generate AI Career Discovery recommendations", "href": "/career-discovery", "priority": "Medium"})
    if not active_roadmap:
        next_actions.append({"title": "Create a personalized learning roadmap", "href": "/roadmap", "priority": "High"})
    elif completed_milestones < total_milestones:
        next_actions.append({"title": f"Complete next roadmap milestone ({total_milestones - completed_milestones} remaining)", "href": "/roadmap", "priority": "Medium"})
    if len(interviews) == 0:
        next_actions.append({"title": "Take your first AI Mock Interview", "href": "/mock-interview", "priority": "Medium"})

    career_goal = (
        active_roadmap.target_role
        if active_roadmap
        else (
            profile.preferred_job_roles[0]
            if profile and profile.preferred_job_roles
            else (profile.career_goals[:60] if profile and profile.career_goals else "Not set yet")
        )
    )

    return {
        "welcome_name": current_user.full_name,
        "profile_completion": profile_completion,
        "career_goal": career_goal,
        "technical_skills_count": len(profile.technical_skills or []) if profile else 0,
        "soft_skills_count": len(profile.soft_skills or []) if profile else 0,
        "resume_summary": {
            "has_resume": bool(latest_resume),
            "filename": latest_resume.original_filename if latest_resume else None,
            "ats_score": latest_analysis.ats_score if latest_analysis else None,
            "target_role": latest_analysis.target_role if latest_analysis else None,
        },
        "roadmap_summary": {
            "has_roadmap": bool(active_roadmap),
            "target_role": active_roadmap.target_role if active_roadmap else None,
            "completion_percentage": roadmap_completion,
            "completed_milestones": completed_milestones,
            "total_milestones": total_milestones,
        },
        "applications_summary": {
            "total": len(applications),
            "by_status": status_counts,
            "upcoming_interviews": upcoming_interviews,
        },
        "top_recommendations": [
            {
                "career_title": r.career_title,
                "category": r.category,
                "match_score": r.match_score,
                "missing_skills_count": len(r.missing_skills or []),
            }
            for r in recommendations
        ],
        "interview_trend": interview_trend,
        "counts": {
            "chat_conversations": db.query(AIConversation).filter(AIConversation.user_id == current_user.id).count(),
            "cover_letters": db.query(CoverLetter).filter(CoverLetter.user_id == current_user.id).count(),
            "github_analyses": db.query(GitHubAnalysis).filter(GitHubAnalysis.user_id == current_user.id).count(),
            "unread_notifications": unread_notifications,
        },
        "recent_activities": recent_activities[:6],
        "recommended_next_actions": next_actions[:5],
    }
