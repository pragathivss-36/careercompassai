from datetime import datetime, timezone
from typing import Dict
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.core.database import get_db
from app.core.security import get_current_user
from app.models.jobs import JobAlert, JobApplication, JobListing
from app.models.notifications import Notification
from app.models.user import User
from app.schemas.jobs import ApplicationCreateRequest, ApplicationUpdateRequest, JobAlertCreateRequest
from app.services.job_feed import ensure_demo_jobs_seeded

router = APIRouter(prefix="/api/applications", tags=["Application Tracker & Job Alerts"])
settings = get_settings()


@router.get("")
def list_applications(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    apps = (
        db.query(JobApplication)
        .filter(JobApplication.user_id == current_user.id)
        .order_by(JobApplication.application_date.desc(), JobApplication.created_at.desc())
        .all()
    )
    counts: Dict[str, int] = {
        "Saved": 0,
        "Applied": 0,
        "Assessment": 0,
        "Interview": 0,
        "Selected": 0,
        "Rejected": 0,
    }
    for a in apps:
        counts[a.status] = counts.get(a.status, 0) + 1

    return {
        "applications": [
            {
                "id": a.id,
                "job_listing_id": a.job_listing_id,
                "company": a.company,
                "position": a.position,
                "location": a.location,
                "application_date": a.application_date,
                "job_url": a.job_url,
                "status": a.status,
                "interview_date": a.interview_date,
                "notes": a.notes,
                "created_at": a.created_at,
                "updated_at": a.updated_at,
            }
            for a in apps
        ],
        "summary": counts,
        "total": len(apps),
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def create_application(
    payload: ApplicationCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app_item = JobApplication(
        user_id=current_user.id,
        job_listing_id=payload.job_listing_id,
        company=payload.company.strip(),
        position=payload.position.strip(),
        location=payload.location,
        application_date=payload.application_date,
        job_url=payload.job_url,
        status=payload.status,
        interview_date=payload.interview_date,
        notes=payload.notes,
    )
    db.add(app_item)
    db.commit()
    db.refresh(app_item)
    return {
        "id": app_item.id,
        "company": app_item.company,
        "position": app_item.position,
        "status": app_item.status,
        "application_date": app_item.application_date,
    }


@router.put("/{application_id}")
def update_application(
    application_id: int,
    payload: ApplicationUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app_item = (
        db.query(JobApplication)
        .filter(JobApplication.id == application_id, JobApplication.user_id == current_user.id)
        .first()
    )
    if not app_item:
        raise HTTPException(status_code=404, detail="Application not found.")

    for k, v in payload.model_dump(exclude_unset=True).items():
        setattr(app_item, k, v)
    db.commit()
    db.refresh(app_item)
    return {"id": app_item.id, "status": app_item.status, "updated_at": app_item.updated_at}


@router.delete("/{application_id}")
def delete_application(
    application_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    app_item = (
        db.query(JobApplication)
        .filter(JobApplication.id == application_id, JobApplication.user_id == current_user.id)
        .first()
    )
    if not app_item:
        raise HTTPException(status_code=404, detail="Application not found.")
    db.delete(app_item)
    db.commit()
    return {"message": "Application deleted."}


@router.get("/alerts")
def list_job_alerts(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    alerts = (
        db.query(JobAlert)
        .filter(JobAlert.user_id == current_user.id)
        .order_by(JobAlert.created_at.desc())
        .all()
    )
    return {
        "alerts": [
            {
                "id": al.id,
                "title": al.title,
                "preferred_roles": al.preferred_roles,
                "preferred_locations": al.preferred_locations,
                "required_skills": al.required_skills,
                "job_type": al.job_type,
                "is_active": al.is_active,
                "email_enabled": al.email_enabled,
                "last_checked_at": al.last_checked_at,
                "created_at": al.created_at,
            }
            for al in alerts
        ],
        "email_provider_configured": settings.is_email_configured,
    }


@router.post("/alerts", status_code=status.HTTP_201_CREATED)
def create_job_alert(
    payload: JobAlertCreateRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    ensure_demo_jobs_seeded(db)
    email_flag = payload.email_enabled and settings.is_email_configured
    alert = JobAlert(
        user_id=current_user.id,
        title=payload.title.strip(),
        preferred_roles=payload.preferred_roles,
        preferred_locations=payload.preferred_locations,
        required_skills=payload.required_skills,
        job_type=payload.job_type,
        email_enabled=email_flag,
        last_checked_at=datetime.now(timezone.utc),
    )
    db.add(alert)
    db.flush()

    # Run immediate in-app alert check against job_listings
    listings = db.query(JobListing).all()
    matched_titles = []
    for job in listings:
        role_hit = not payload.preferred_roles or any(
            r.lower() in job.title.lower() for r in payload.preferred_roles
        )
        loc_hit = not payload.preferred_locations or any(
            loc.lower() in job.location.lower() for loc in payload.preferred_locations
        )
        if role_hit and loc_hit:
            matched_titles.append(f"{job.title} ({job.company})")

    if matched_titles:
        db.add(
            Notification(
                user_id=current_user.id,
                title=f"Job Alert '{alert.title}': {len(matched_titles)} matches",
                message=f"Matching opportunities found: {', '.join(matched_titles[:3])}.",
                notification_type="job_alert",
                link_url="/jobs",
            )
        )

    db.commit()
    db.refresh(alert)
    return {
        "id": alert.id,
        "title": alert.title,
        "matched_count": len(matched_titles),
        "email_enabled": alert.email_enabled,
        "email_note": (
            "In-app alert active. Email notifications require SMTP configuration."
            if payload.email_enabled and not settings.is_email_configured
            else "In-app alert created."
        ),
    }


@router.delete("/alerts/{alert_id}")
def delete_job_alert(
    alert_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    alert = db.query(JobAlert).filter(JobAlert.id == alert_id, JobAlert.user_id == current_user.id).first()
    if not alert:
        raise HTTPException(status_code=404, detail="Job alert not found.")
    db.delete(alert)
    db.commit()
    return {"message": "Job alert deleted."}
