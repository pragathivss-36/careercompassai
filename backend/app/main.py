
from contextlib import asynccontextmanager

from fastapi import FastAPI, Response
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import get_settings
from app.core.database import Base, SessionLocal, engine

import app.models  # noqa: F401

from app.routers import (
    applications,
    auth,
    career,
    chat,
    cover_letters,
    dashboard,
    gap,
    github,
    interviews,
    jobs,
    notifications,
    profile,
    resumes,
    roadmap,
)

from app.services.job_feed import ensure_demo_jobs_seeded


settings = get_settings()


# ------------------------------------------
# APPLICATION LIFESPAN
# ------------------------------------------

@asynccontextmanager
async def lifespan(app: FastAPI):

    Base.metadata.create_all(bind=engine)

    db = SessionLocal()

    try:
        ensure_demo_jobs_seeded(db)
    finally:
        db.close()

    yield


# ------------------------------------------
# FASTAPI APPLICATION
# ------------------------------------------

app = FastAPI(
    title="CareerCompass AI API",
    description=(
        "Complete AI-Powered Career Development Platform "
        "powered by OpenRouter & NVIDIA Nemotron."
    ),
    version="1.0.0",
    lifespan=lifespan,
)


# ------------------------------------------
# CORS CONFIGURATION
# ------------------------------------------

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        *settings.cors_origins_list,
        "https://careercompassai-gamma.vercel.app",
    ],

    allow_origin_regex=(
        r"^https://careercompassai-[a-z0-9]+-"
        r"saiyasaswi98-4682s-projects\.vercel\.app$"
    ),

    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ------------------------------------------
# API ROUTERS
# ------------------------------------------

app.include_router(auth.router)
app.include_router(profile.router)
app.include_router(resumes.router)
app.include_router(career.router)
app.include_router(gap.router)
app.include_router(roadmap.router)
app.include_router(jobs.router)
app.include_router(chat.router)
app.include_router(interviews.router)
app.include_router(cover_letters.router)
app.include_router(github.router)
app.include_router(applications.router)
app.include_router(notifications.router)
app.include_router(dashboard.router)


# ------------------------------------------
# HEALTH CHECK
# ------------------------------------------

@app.get("/api/health")
def health_check():

    db_backend = (
        "postgresql"
        if "postgresql" in settings.DATABASE_URL
        else "sqlite"
    )

    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "database_backend": db_backend,
        "ai_configured": settings.is_openrouter_configured,
        "primary_model": settings.OPENROUTER_MODEL,
        "fallback_model": settings.OPENROUTER_FALLBACK_MODEL,
        "email_configured": settings.is_email_configured,
    }


# ------------------------------------------
# HEAD HEALTH CHECK
# ------------------------------------------

@app.head("/api/health")
def health_check_head():

    return Response(status_code=200)
