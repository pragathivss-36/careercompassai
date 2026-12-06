from datetime import datetime, timezone
from typing import Any, Dict, List
import logging

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.jobs import JobListing

logger = logging.getLogger(__name__)
settings = get_settings()

DEMO_JOB_LISTINGS: List[Dict[str, Any]] = [
    {
        "external_id": "demo-fresher-sde-1",
        "title": "Associate Software Engineer (Fresher / 2026 Batch)",
        "company": "Vanguard Cloud Systems (Demo Listing)",
        "location": "Hyderabad, India (Hybrid)",
        "job_type": "fresher",
        "experience_level": "Fresher / 0-1 Years",
        "required_skills": ["Python", "JavaScript", "SQL", "REST API", "Git"],
        "eligibility": "B.Tech / B.E. (CSE, IT, ECE) graduating 2025/2026 with >= 6.5 CGPA.",
        "description": "Sample demo listing illustrating entry-level full-stack backend & API engineering roles for engineering graduates.",
        "source": "CareerCompass Demo Feed (Sample Data — Not a Live Employer Posting)",
        "is_demo": True,
        "published_at": datetime(2026, 12, 1, tzinfo=timezone.utc),
        "application_url": "https://www.ncs.gov.in/",
    },
    {
        "external_id": "demo-ai-intern-2",
        "title": "AI & Machine Learning Intern",
        "company": "Deccan Analytics Lab (Demo Listing)",
        "location": "Bengaluru, India",
        "job_type": "internship",
        "experience_level": "Student / Intern",
        "required_skills": ["Python", "NumPy", "Pandas", "Scikit-Learn", "Machine Learning"],
        "eligibility": "3rd/Final year B.Tech or M.Tech students with hands-on ML/NLP projects.",
        "description": "Sample demo listing for an applied ML internship covering data preprocessing, model evaluation, and FastAPI deployment.",
        "source": "CareerCompass Demo Feed (Sample Data — Not a Live Employer Posting)",
        "is_demo": True,
        "published_at": datetime(2026, 12, 2, tzinfo=timezone.utc),
        "application_url": "https://internship.aicte-india.org/",
    },
    {
        "external_id": "demo-ds-fresher-3",
        "title": "Junior Data Analyst / Data Scientist",
        "company": "Kaveri FinTech Insights (Demo Listing)",
        "location": "Chennai, India",
        "job_type": "fresher",
        "experience_level": "Fresher / 0-1 Years",
        "required_skills": ["Python", "SQL", "Pandas", "Statistics", "Data Visualization", "Power BI"],
        "eligibility": "Graduates in CS, Data Science, Statistics, or Engineering.",
        "description": "Sample demo listing for entry-level data science & analytics roles analyzing customer funnels and building KPI dashboards.",
        "source": "CareerCompass Demo Feed (Sample Data — Not a Live Employer Posting)",
        "is_demo": True,
        "published_at": datetime(2026, 12, 3, tzinfo=timezone.utc),
        "application_url": "https://www.ncs.gov.in/",
    },
    {
        "external_id": "demo-web-intern-4",
        "title": "Frontend React & TypeScript Intern",
        "company": "PixelCraft Digital (Demo Listing)",
        "location": "Remote (India)",
        "job_type": "internship",
        "experience_level": "Student / Intern",
        "required_skills": ["HTML", "CSS", "JavaScript", "TypeScript", "React", "Tailwind CSS"],
        "eligibility": "Undergraduate students with deployed React/Next.js GitHub projects.",
        "description": "Sample demo listing for frontend internship building accessible dashboards and interactive UI flows.",
        "source": "CareerCompass Demo Feed (Sample Data — Not a Live Employer Posting)",
        "is_demo": True,
        "published_at": datetime(2026, 12, 4, tzinfo=timezone.utc),
        "application_url": "https://internship.aicte-india.org/",
    },
    {
        "external_id": "demo-cloud-5",
        "title": "Junior Cloud & DevOps Trainee",
        "company": "SkyMesh Infrastructure (Demo Listing)",
        "location": "Pune, India",
        "job_type": "full-time",
        "experience_level": "0-2 Years",
        "required_skills": ["Linux", "Docker", "Git", "AWS", "CI/CD", "Python"],
        "eligibility": "B.Tech / B.E. graduates familiar with Linux containers and cloud fundamentals.",
        "description": "Sample demo listing for cloud infrastructure automation, container orchestration, and observability.",
        "source": "CareerCompass Demo Feed (Sample Data — Not a Live Employer Posting)",
        "is_demo": True,
        "published_at": datetime(2026, 12, 5, tzinfo=timezone.utc),
        "application_url": "https://www.ncs.gov.in/",
    },
    {
        "external_id": "demo-cyber-6",
        "title": "Junior Security Operations Analyst",
        "company": "Aegis Cyber Defense (Demo Listing)",
        "location": "Hyderabad, India",
        "job_type": "full-time",
        "experience_level": "Fresher / 0-2 Years",
        "required_skills": ["Cybersecurity", "Network Security", "Linux", "OWASP", "Python"],
        "eligibility": "Graduates with foundational knowledge of TCP/IP, Linux, and OWASP Top 10.",
        "description": "Sample demo listing for SOC monitoring, vulnerability triage, and web application security reviews.",
        "source": "CareerCompass Demo Feed (Sample Data — Not a Live Employer Posting)",
        "is_demo": True,
        "published_at": datetime(2026, 12, 5, tzinfo=timezone.utc),
        "application_url": "https://www.ncs.gov.in/",
    },
]


def ensure_demo_jobs_seeded(db: Session) -> None:
    existing_demo = db.query(JobListing).filter(JobListing.is_demo.is_(True)).count()
    if existing_demo > 0:
        return
    for item in DEMO_JOB_LISTINGS:
        db.add(JobListing(**item))
    db.commit()


async def fetch_public_job_feeds(db: Session, limit: int = 15) -> Dict[str, Any]:
    """
    Fetches permitted public JSON job APIs (Remotive & Arbeitnow) when enabled and online.
    Never scrapes restricted websites; stores real source & published date.
    """
    added_count = 0
    errors: List[str] = []

    if settings.JOB_FEED_REMOTIVE_ENABLED:
        try:
            async with httpx.AsyncClient(timeout=12) as client:
                resp = await client.get("https://remotive.com/api/remote-jobs?limit=15")
                if resp.status_code == 200:
                    jobs = resp.json().get("jobs", [])[:limit]
                    for j in jobs:
                        ext_id = f"remotive-{j.get('id')}"
                        if db.query(JobListing).filter(JobListing.external_id == ext_id).first():
                            continue
                        tags = [t for t in (j.get("tags") or []) if isinstance(t, str)][:8]
                        pub_str = j.get("publication_date")
                        pub_dt = None
                        if pub_str:
                            try:
                                pub_dt = datetime.fromisoformat(pub_str.replace("Z", "+00:00"))
                            except Exception:
                                pub_dt = None
                        raw_desc = (j.get("description") or "")[:1200]
                        db.add(
                            JobListing(
                                external_id=ext_id,
                                title=j.get("title", "Software Role")[:250],
                                company=j.get("company_name", "Unknown")[:195],
                                location=j.get("candidate_required_location", "Remote")[:195],
                                job_type="internship" if "intern" in (j.get("title", "").lower()) else "full-time",
                                experience_level="Entry / Mid" if "senior" not in j.get("title", "").lower() else "Experienced",
                                required_skills=tags or ["Software Engineering"],
                                eligibility="See official Remotive posting for full eligibility details.",
                                description=raw_desc,
                                source="Remotive Public API (remotive.com)",
                                is_demo=False,
                                published_at=pub_dt,
                                application_url=j.get("url", "https://remotive.com"),
                            )
                        )
                        added_count += 1
        except Exception as exc:
            logger.info("Remotive feed unavailable: %s", exc)
            errors.append(f"Remotive API unavailable: {exc}")

    db.commit()
    return {"added": added_count, "errors": errors}
