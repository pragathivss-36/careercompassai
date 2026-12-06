import io
import os
import sys
from pathlib import Path

import fitz
import pytest
from docx import Document
from fastapi.testclient import TestClient

# Add backend/ to sys.path
BACKEND_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(BACKEND_ROOT))

# Configure isolated test SQLite DB and storage directory
os.environ["DATABASE_URL"] = f"sqlite:///{(BACKEND_ROOT / 'test_careercompass.db').as_posix()}"
os.environ["RESUME_STORAGE_DIR"] = (BACKEND_ROOT / "test_storage_resumes").as_posix()
os.environ["OPENROUTER_API_KEY"] = "YOUR_EXISTING_OPENROUTER_API_KEY"

from app.core.database import Base, engine  # noqa: E402
from app.main import app  # noqa: E402
from app.services.ai_service import NemotronAIService, _extract_json_block  # noqa: E402


@pytest.fixture(scope="module")
def client():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as c:
        yield c
    Base.metadata.drop_all(bind=engine)
    test_db = BACKEND_ROOT / "test_careercompass.db"
    if test_db.exists():
        test_db.unlink()


def _create_sample_pdf_bytes() -> bytes:
    doc = fitz.open()
    page = doc.new_page()
    text = (
        "Pragathi Rao\n"
        "pragathi@example.edu | +91 9876543210 | github.com/pragathi-dev\n"
        "EDUCATION\n"
        "B.Tech in Computer Science & Engineering, Narayana Engineering College, Nellore (2026)\n"
        "SKILLS\n"
        "Python, SQL, Pandas, NumPy, React, FastAPI, Git, Communication, Teamwork\n"
        "PROJECTS\n"
        "CareerCompass AI - Built an AI career platform using FastAPI and Next.js\n"
        "Student Placement Predictor - Built ML classifier with Scikit-Learn\n"
        "EXPERIENCE\n"
        "Software Intern at TechLab (Summer 2025) - Developed REST APIs\n"
    )
    page.insert_text((72, 72), text)
    return doc.tobytes()


def _create_sample_docx_bytes() -> bytes:
    doc = Document()
    doc.add_heading("Pragathi Rao", level=0)
    doc.add_paragraph("pragathi.docx@example.edu | +91 9876543210")
    doc.add_heading("EDUCATION", level=1)
    doc.add_paragraph("B.Tech CSE, Narayana Engineering College, Nellore")
    doc.add_heading("SKILLS", level=1)
    doc.add_paragraph("Python, PostgreSQL, Docker, TypeScript, React")
    doc.add_heading("PROJECTS", level=1)
    doc.add_paragraph("AI Resume Analyzer using PyMuPDF and FastAPI")
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_health_and_protected_route(client: TestClient):
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

    # Protected route rejects unauthenticated access
    r_unauth = client.get("/api/dashboard")
    assert r_unauth.status_code == 401


def test_auth_lifecycle_and_password_reset(client: TestClient):
    # Register
    reg = client.post(
        "/api/auth/register",
        json={
            "full_name": "Pragathi Test",
            "email": "pragathi.test@example.com",
            "password": "StrongPass@2026",
        },
    )
    assert reg.status_code == 201
    token = reg.json()["session_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # Me
    me = client.get("/api/auth/me", headers=headers)
    assert me.status_code == 200
    assert me.json()["email"] == "pragathi.test@example.com"

    # Logout revokes session
    out = client.post("/api/auth/logout", headers=headers)
    assert out.status_code == 200
    assert client.get("/api/auth/me", headers=headers).status_code == 401

    # Forgot + Reset password
    fp = client.post("/api/auth/forgot-password", json={"email": "pragathi.test@example.com"})
    assert fp.status_code == 200
    reset_tok = fp.json().get("reset_token_preview")
    assert reset_tok

    rp = client.post(
        "/api/auth/reset-password",
        json={"token": reset_tok, "new_password": "NewStrongPass@2026"},
    )
    assert rp.status_code == 200

    # Login with new password
    login = client.post(
        "/api/auth/login",
        json={"email": "pragathi.test@example.com", "password": "NewStrongPass@2026"},
    )
    assert login.status_code == 200


def test_full_end_to_end_modules(client: TestClient):
    login = client.post(
        "/api/auth/login",
        json={"email": "pragathi.test@example.com", "password": "NewStrongPass@2026"},
    )
    assert login.status_code == 200
    headers = {"Authorization": f"Bearer {login.json()['session_token']}"}

    # 1. Profile & Onboarding
    prof = client.put(
        "/api/profile",
        headers=headers,
        json={
            "college_university": "Narayana Engineering College, Nellore",
            "degree": "B.Tech",
            "department": "CSE",
            "graduation_year": 2026,
            "technical_skills": ["Python", "NumPy", "Pandas", "SQL"],
            "soft_skills": ["Communication", "Problem Solving"],
            "interests": ["Data Science", "Artificial Intelligence"],
            "preferred_job_roles": ["Data Scientist"],
            "preferred_job_locations": ["Hyderabad", "Remote"],
            "career_goals": "Become a Data Scientist",
            "complete_onboarding": True,
        },
    )
    assert prof.status_code == 200
    assert prof.json()["onboarding_completed"] is True

    # 2. Resume Upload (PDF + DOCX) & Analysis & Download
    pdf_up = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={"file": ("pragathi_resume.pdf", _create_sample_pdf_bytes(), "application/pdf")},
    )
    assert pdf_up.status_code == 201
    resume_id = pdf_up.json()["id"]
    assert "Python" in pdf_up.json()["parsed_sections"]["technical_skills"]

    docx_up = client.post(
        "/api/resumes/upload",
        headers=headers,
        files={
            "file": (
                "pragathi_resume.docx",
                _create_sample_docx_bytes(),
                "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            )
        },
    )
    assert docx_up.status_code == 201

    analysis = client.post(
        "/api/resumes/analyze",
        headers=headers,
        json={
            "resume_id": resume_id,
            "target_role": "Data Scientist",
            "target_job_description": "Looking for Data Scientist with Python, SQL, Machine Learning, Statistics, Deep Learning.",
        },
    )
    assert analysis.status_code == 200
    a_data = analysis.json()
    assert 0 <= a_data["ats_score"] <= 100
    assert "Machine Learning" in a_data["missing_keywords"]

    dl = client.get(f"/api/resumes/analyses/{a_data['id']}/download", headers=headers)
    assert dl.status_code == 200
    assert len(dl.content) > 500

    # 3. Career Discovery
    cat = client.get("/api/career/catalog", headers=headers)
    assert cat.status_code == 200
    assert len(cat.json()["careers"]) >= 9

    recs = client.post("/api/career/recommendations/generate", headers=headers, json={})
    assert recs.status_code == 200
    assert len(recs.json()) >= 3

    # 4. Career Gap Detector
    gap = client.post(
        "/api/career-gap/analyze",
        headers=headers,
        json={"target_role": "Data Scientist"},
    )
    assert gap.status_code == 200
    assert "Python" in gap.json()["existing_skills"]
    assert "Statistics" in gap.json()["missing_skills"]

    # 5. Roadmap + Milestone Toggle + Custom Milestone
    rm = client.post(
        "/api/roadmaps/generate",
        headers=headers,
        json={"target_role": "Data Scientist", "weekly_hours": 10},
    )
    assert rm.status_code == 201
    rm_data = rm.json()
    first_m_id = rm_data["milestones"][0]["id"]
    toggle = client.patch(
        f"/api/roadmaps/milestones/{first_m_id}",
        headers=headers,
        json={"is_completed": True, "notes": "Completed week 1"},
    )
    assert toggle.status_code == 200
    assert toggle.json()["is_completed"] is True

    custom_m = client.post(
        "/api/roadmaps/milestones/custom",
        headers=headers,
        json={"roadmap_id": rm_data["id"], "title": "Publish Kaggle Notebook"},
    )
    assert custom_m.status_code == 201

    # 6. Chatbot
    chat_res = client.post(
        "/api/chat/send",
        headers=headers,
        json={"message": "What should I learn next for Data Science?"},
    )
    assert chat_res.status_code == 200
    conv_id = chat_res.json()["conversation_id"]
    hist = client.get(f"/api/chat/conversations/{conv_id}/messages", headers=headers)
    assert hist.status_code == 200
    assert len(hist.json()["messages"]) == 2

    # 7. Jobs + JD Match
    jobs = client.get("/api/jobs", headers=headers)
    assert jobs.status_code == 200
    assert jobs.json()["total"] >= 5

    jm = client.post(
        "/api/jobs/match",
        headers=headers,
        json={
            "target_title": "Data Science Intern",
            "job_description": "Fresher intern role requiring Python, Pandas, SQL, and Machine Learning.",
        },
    )
    assert jm.status_code == 201
    assert jm.json()["match_percentage"] > 0

    # 8. Mock Interview
    iv = client.post(
        "/api/interviews/start",
        headers=headers,
        json={
            "target_role": "Data Scientist",
            "experience_level": "Fresher / Student",
            "interview_type": "Mixed",
            "difficulty": "Medium",
            "total_questions": 3,
        },
    )
    assert iv.status_code == 201
    iv_id = iv.json()["id"]
    ans = client.post(
        f"/api/interviews/{iv_id}/answer",
        headers=headers,
        json={
            "question_number": 1,
            "user_answer": "I built a student placement predictor using Python, Pandas, and Scikit-Learn with cross validation.",
        },
    )
    assert ans.status_code == 200
    assert ans.json()["average_score"] is not None

    # 9. Cover Letter
    cl = client.post(
        "/api/cover-letters/generate",
        headers=headers,
        json={
            "document_type": "cover_letter",
            "target_job_title": "Data Science Intern",
            "company_name": "Deccan Analytics",
        },
    )
    assert cl.status_code == 201
    assert "Deccan Analytics" in cl.json()["content"]

    # 10. Applications & Alerts
    app_create = client.post(
        "/api/applications",
        headers=headers,
        json={
            "company": "Deccan Analytics",
            "position": "Data Science Intern",
            "application_date": "2026-12-06",
            "status": "Applied",
        },
    )
    assert app_create.status_code == 201

    alert_create = client.post(
        "/api/applications/alerts",
        headers=headers,
        json={"title": "Data Roles", "preferred_roles": ["Data"], "preferred_locations": ["Hyderabad"]},
    )
    assert alert_create.status_code == 201

    # 11. Progress Dashboard reflects real DB data
    dash = client.get("/api/dashboard", headers=headers)
    assert dash.status_code == 200
    d_json = dash.json()
    assert d_json["resume_summary"]["has_resume"] is True
    assert d_json["roadmap_summary"]["has_roadmap"] is True
    assert d_json["applications_summary"]["total"] == 1

    # 12. Account Deletion cleans up
    del_acc = client.delete("/api/auth/account", headers=headers)
    assert del_acc.status_code == 200


@pytest.mark.asyncio
async def test_ai_service_json_extraction_and_fallback(monkeypatch):
    # Test JSON fence stripping and <think> tag removal
    sample = "<think>reasoning</think>\n```json\n{\"summary\": \"ok\", \"items\": [1, 2]}\n```"
    parsed = _extract_json_block(sample)
    assert parsed["summary"] == "ok"

    # Test primary -> fallback model transition on error
    svc = NemotronAIService()
    monkeypatch.setattr("app.services.ai_service.settings.OPENROUTER_API_KEY", "sk-or-test-key")
    calls = []

    async def fake_post(model, messages, temperature=0.3, max_tokens=2400, response_format_json=False):
        calls.append(model)
        if model == svc.primary_model:
            raise RuntimeError("Simulated primary timeout")
        return '{"summary": "fallback worked"}'

    monkeypatch.setattr(svc, "_post_chat_completion", fake_post)
    result, used_model, is_ai = await svc.generate_json("sys", "usr", required_keys=["summary"])
    assert result["summary"] == "fallback worked"
    assert used_model == svc.fallback_model
    assert is_ai is True
    assert calls == [svc.primary_model, svc.fallback_model]
