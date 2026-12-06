# CareerCompass AI

**Tagline:** *Navigate Your Future. Discover Your Potential.*  
**Project Owner:** Pragathi  
**Institution:** Narayana Engineering College, Nellore  
**Hackathon:** PromptWars × Narayana 2026  
**Theme:** AI for Education, Employability & Career Development

CareerCompass AI is a full-stack, production-quality AI career development platform built with **Next.js (TypeScript + Tailwind CSS + Recharts)**, **Python FastAPI**, **PostgreSQL** (with Alembic migrations and SQLite zero-config dev fallback), and **OpenRouter + NVIDIA Nemotron** (`nvidia/nemotron-3-ultra-550b-a55b:free` with `nvidia/nemotron-3-nano-30b-a3b:free` fallback).

---

## Architecture & Tech Stack

- **Frontend:** Next.js 14 (App Router), React 18, TypeScript, Tailwind CSS (Dark Charcoal + Pink/Yellow/Cyan/Green accents), Recharts, Lucide Icons.
- **Backend:** Python 3.10+, FastAPI, SQLAlchemy 2.0, Alembic, Pydantic v2.
- **Database:** PostgreSQL 16 (`backend/db/schema.sql`, `docker-compose.yml`, Alembic migrations). Supports SQLite for local zero-DB testing.
- **AI Integration:** OpenRouter REST API (`nvidia/nemotron-3-ultra-550b-a55b:free` primary, `nvidia/nemotron-3-nano-30b-a3b:free` fallback) with timeouts, rate-limit retries, structured JSON parsing, and schema validation.
- **Document Processing:** PyMuPDF (`fitz`) + `pdfplumber` for PDFs, `python-docx` for DOCX parsing and factual improved resume generation.
- **Authentication:** HTTP-only signed session cookies + Bearer session tokens backed by server-side `user_sessions` table, `bcrypt` password hashing, password strength validation, and password reset workflow.

---

## Project Structure

```text
CareerCompassAI/
├── .env.example
├── docker-compose.yml
├── README.md
├── backend/
│   ├── requirements.txt
│   ├── alembic.ini
│   ├── alembic/
│   ├── db/schema.sql
│   ├── app/
│   │   ├── main.py
│   │   ├── core/          # config, database, security
│   │   ├── models/        # 24 normalized SQLAlchemy models
│   │   ├── schemas/       # Pydantic v2 request/response schemas
│   │   ├── services/      # Nemotron AI, PDF/DOCX parser, ATS/skill matcher, GitHub, Job feeds
│   │   └── routers/       # Modular FastAPI routers
│   └── tests/
│       └── test_end_to_end.py
└── frontend/
    ├── package.json
    ├── next.config.mjs    # Proxies /api/* to FastAPI backend
    └── src/app/           # All 16+ pages
```

---

## Local Setup Instructions

### 1. Configure Environment Variables

Copy `.env.example` to `.env` in the project root and insert your existing OpenRouter API key:

```env
OPENROUTER_API_KEY=YOUR_EXISTING_OPENROUTER_API_KEY
OPENROUTER_MODEL=nvidia/nemotron-3-ultra-550b-a55b:free
OPENROUTER_FALLBACK_MODEL=nvidia/nemotron-3-nano-30b-a3b:free
```

### 2. Database Setup (PostgreSQL Recommended)

**Option A — Docker Compose (PostgreSQL 16):**
```bash
docker compose up -d postgres
```
Then set `DATABASE_URL` in `.env`:
```env
DATABASE_URL=postgresql+psycopg2://careercompass:careercompass@localhost:5432/careercompass_ai
```
Run Alembic migrations:
```bash
cd backend
.\.venv\Scripts\alembic upgrade head
```

**Option B — Local Zero-Config SQLite (for quick local testing without PostgreSQL installed):**  
Keep `DATABASE_URL=sqlite:///./careercompass_dev.db` in `.env`; FastAPI initializes tables automatically on startup.

### 3. Run the Backend (FastAPI)

```powershell
cd backend
.\.venv\Scripts\python.exe -m venv .venv   # if not already created
.\.venv\Scripts\pip.exe install -r requirements.txt
.\.venv\Scripts\uvicorn.exe app.main:app --reload --host 127.0.0.1 --port 8000
```
API interactive docs (Swagger UI): `http://127.0.0.1:8000/docs`

### 4. Run the Frontend (Next.js)

```powershell
cd frontend
npm install
npm run dev
```
Open `http://localhost:3000` in your browser.

---

## Running Automated Tests

```powershell
.\backend\.venv\Scripts\pytest.exe backend\tests\test_end_to_end.py -v
```
Frontend production build check:
```powershell
npm run build --prefix frontend
```

---

## API Documentation Summary

- **Auth (`/api/auth`):** `POST /register`, `POST /login`, `POST /logout`, `GET /me`, `POST /forgot-password`, `POST /reset-password`, `DELETE /account`
- **Profile (`/api/profile`):** `GET /`, `PUT /`
- **Resumes (`/api/resumes`):** `POST /upload`, `GET /`, `DELETE /{id}`, `POST /analyze`, `GET /{id}/analyses`, `GET /analyses/{id}/download`
- **Career Discovery (`/api/career`):** `GET /catalog`, `GET /recommendations`, `POST /recommendations/generate`
- **Career Gap (`/api/career-gap`):** `POST /analyze`
- **Roadmaps (`/api/roadmaps`):** `GET /`, `POST /generate`, `PATCH /milestones/{id}`, `POST /milestones/custom`
- **Jobs (`/api/jobs`):** `GET /`, `POST /refresh`, `POST /{id}/save`, `POST /match`, `GET /matches`
- **Chatbot (`/api/chat`):** `GET /suggestions`, `GET /conversations`, `POST /conversations`, `GET /conversations/{id}/messages`, `DELETE /conversations/{id}`, `POST /send`
- **Mock Interview (`/api/interviews`):** `GET /`, `POST /start`, `POST /{id}/answer`
- **Cover Letters (`/api/cover-letters`):** `GET /`, `POST /generate`, `PUT /{id}`, `GET /{id}/download`, `DELETE /{id}`
- **GitHub Analyzer (`/api/github`):** `GET /history`, `POST /analyze`
- **Applications & Alerts (`/api/applications`):** `GET /`, `POST /`, `PUT /{id}`, `DELETE /{id}`, `GET /alerts`, `POST /alerts`, `DELETE /alerts/{id}`
- **Notifications & Dashboard:** `GET /api/notifications`, `POST /api/notifications/mark-all-read`, `GET /api/dashboard`, `GET /api/health`

---

## Completed Features

- **Phase 1 (MVP):** Full auth + password reset + account deletion, onboarding wizard, PDF/DOCX resume upload & transparent ATS analysis + factual DOCX export, Career Discovery (9+ domains), Career Gap Detector with Recharts visuals, Personalized Career Roadmap with ESCO/O*NET alignment + verified official docs + milestone tracking + custom milestones, Context-aware AI Career Chatbot, Real-data Progress Dashboard, PostgreSQL schema + Alembic migrations.
- **Phase 2 (Career Preparation):** Job & Internship Discovery + JD Match Analyzer, Cover Letter & Career Email Generator, AI Mock Interview Coach (5-dimension rubric + stronger answer examples), Application Tracker & In-App Job Alerts, Official GitHub REST API Portfolio Analyzer.
- **Phase 3 (Advanced Personalization):** Browser Voice Interview Practice (Web Speech API `SpeechRecognition` + `speechSynthesis`), Multilingual AI Mentor & Settings (English, Hindi, Telugu), Advanced Analytics charts on Dashboard, In-App Notification Center.

## Remaining Integrations Requiring External Credentials

1. **OpenRouter Live AI Inference:** Insert your `OPENROUTER_API_KEY` in `.env` to switch from transparent local deterministic fallbacks to live NVIDIA Nemotron (`nvidia/nemotron-3-ultra-550b-a55b:free` + `nvidia/nemotron-3-nano-30b-a3b:free`).
2. **PostgreSQL Server:** Provide a running PostgreSQL instance (e.g. via `docker compose up -d postgres`) and set `DATABASE_URL`.
3. **Optional Email Job Alerts (`SMTP_*`):** Configure `SMTP_HOST`, `SMTP_USER`, `SMTP_PASSWORD`, and `SMTP_FROM_EMAIL` in `.env` to enable outbound email notifications alongside in-app job alerts.
4. **Optional GitHub Higher Rate Limits (`GITHUB_TOKEN`):** Unauthenticated GitHub REST API allows 60 requests/hour; add `GITHUB_TOKEN` for 5,000 requests/hour.
5. **Optional Embedding Model (`OPENROUTER_EMBEDDING_MODEL`):** Currently uses transparent lexical + skill-taxonomy matching fallback; set `OPENROUTER_EMBEDDING_MODEL` if you configure a dedicated embedding endpoint.

---

## Deployment Instructions

1. Provision a PostgreSQL 16 database and run `alembic upgrade head` in `backend/`.
2. Deploy `backend/` behind Gunicorn/Uvicorn (`uvicorn app.main:app --host 0.0.0.0 --port 8000`) with `APP_ENV=production` and a strong `SECRET_KEY`.
3. Deploy `frontend/` (`npm run build && npm run start`) with `BACKEND_URL` pointing to your FastAPI service URL.
