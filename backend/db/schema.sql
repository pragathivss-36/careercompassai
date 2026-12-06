-- ============================================================================
-- CareerCompass AI - Normalized PostgreSQL Database Schema
-- Project Owner: Pragathi | Narayana Engineering College, Nellore
-- ============================================================================

CREATE TABLE IF NOT EXISTS users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    onboarding_completed BOOLEAN NOT NULL DEFAULT FALSE,
    preferred_language VARCHAR(20) NOT NULL DEFAULT 'en',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_users_email ON users(email);

CREATE TABLE IF NOT EXISTS user_sessions (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    session_token_hash VARCHAR(128) NOT NULL UNIQUE,
    user_agent VARCHAR(512),
    ip_address VARCHAR(64),
    is_revoked BOOLEAN NOT NULL DEFAULT FALSE,
    expires_at TIMESTAMPTZ NOT NULL,
    last_seen_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_user_sessions_user_id ON user_sessions(user_id);

CREATE TABLE IF NOT EXISTS password_reset_tokens (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash VARCHAR(128) NOT NULL UNIQUE,
    used BOOLEAN NOT NULL DEFAULT FALSE,
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_password_reset_tokens_user_id ON password_reset_tokens(user_id);

CREATE TABLE IF NOT EXISTS user_profiles (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE REFERENCES users(id) ON DELETE CASCADE,
    full_name VARCHAR(255) NOT NULL,
    email VARCHAR(255) NOT NULL,
    phone_number VARCHAR(50),
    college_university VARCHAR(255),
    degree VARCHAR(120),
    department VARCHAR(120),
    graduation_year INTEGER,
    current_academic_year VARCHAR(60),
    cgpa DOUBLE PRECISION,
    technical_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    soft_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    interests JSONB NOT NULL DEFAULT '[]'::jsonb,
    career_goals TEXT,
    preferred_job_roles JSONB NOT NULL DEFAULT '[]'::jsonb,
    preferred_job_locations JSONB NOT NULL DEFAULT '[]'::jsonb,
    experience_level VARCHAR(60) NOT NULL DEFAULT 'Fresher / Student',
    github_username VARCHAR(120),
    linkedin_url VARCHAR(255),
    weekly_learning_hours INTEGER NOT NULL DEFAULT 10,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS skills (
    id SERIAL PRIMARY KEY,
    name VARCHAR(150) NOT NULL UNIQUE,
    normalized_name VARCHAR(150) NOT NULL UNIQUE,
    category VARCHAR(50) NOT NULL DEFAULT 'technical',
    description TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS user_skills (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    skill_id INTEGER NOT NULL REFERENCES skills(id) ON DELETE CASCADE,
    proficiency_level VARCHAR(40) NOT NULL DEFAULT 'intermediate',
    source VARCHAR(40) NOT NULL DEFAULT 'profile',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_user_skill UNIQUE (user_id, skill_id)
);
CREATE INDEX IF NOT EXISTS ix_user_skills_user_id ON user_skills(user_id);

CREATE TABLE IF NOT EXISTS resumes (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    original_filename VARCHAR(255) NOT NULL,
    stored_filename VARCHAR(255) NOT NULL,
    storage_path VARCHAR(512) NOT NULL,
    mime_type VARCHAR(120) NOT NULL,
    file_size_bytes INTEGER NOT NULL,
    extracted_text TEXT NOT NULL,
    parsed_sections JSONB NOT NULL DEFAULT '{}'::jsonb,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_resumes_user_id ON resumes(user_id);

CREATE TABLE IF NOT EXISTS resume_analyses (
    id SERIAL PRIMARY KEY,
    resume_id INTEGER NOT NULL REFERENCES resumes(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    target_role VARCHAR(200),
    target_job_description TEXT,
    ats_score INTEGER NOT NULL,
    ats_breakdown JSONB NOT NULL DEFAULT '{}'::jsonb,
    score_methodology TEXT NOT NULL,
    summary TEXT NOT NULL,
    strengths JSONB NOT NULL DEFAULT '[]'::jsonb,
    weaknesses JSONB NOT NULL DEFAULT '[]'::jsonb,
    missing_sections JSONB NOT NULL DEFAULT '[]'::jsonb,
    technical_skills_found JSONB NOT NULL DEFAULT '[]'::jsonb,
    soft_skills_found JSONB NOT NULL DEFAULT '[]'::jsonb,
    missing_keywords JSONB NOT NULL DEFAULT '[]'::jsonb,
    improvement_recommendations JSONB NOT NULL DEFAULT '[]'::jsonb,
    formatting_suggestions JSONB NOT NULL DEFAULT '[]'::jsonb,
    ats_compatibility_notes TEXT NOT NULL,
    improved_resume_draft TEXT,
    ai_model_used VARCHAR(120) NOT NULL,
    is_ai_generated BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_resume_analyses_user_id ON resume_analyses(user_id);

CREATE TABLE IF NOT EXISTS career_recommendations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    career_title VARCHAR(200) NOT NULL,
    category VARCHAR(120) NOT NULL,
    description TEXT NOT NULL,
    required_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    missing_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    educational_requirements TEXT NOT NULL,
    recommended_projects JSONB NOT NULL DEFAULT '[]'::jsonb,
    learning_resources JSONB NOT NULL DEFAULT '[]'::jsonb,
    recommendation_reason TEXT NOT NULL,
    match_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    esco_onet_reference VARCHAR(255),
    ai_model_used VARCHAR(120) NOT NULL,
    is_ai_generated BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_career_recommendations_user_id ON career_recommendations(user_id);

CREATE TABLE IF NOT EXISTS career_roadmaps (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    target_role VARCHAR(200) NOT NULL,
    experience_level VARCHAR(80) NOT NULL,
    weekly_hours INTEGER NOT NULL DEFAULT 10,
    estimated_total_weeks INTEGER NOT NULL DEFAULT 12,
    overview TEXT NOT NULL,
    esco_onet_alignment TEXT,
    phases JSONB NOT NULL DEFAULT '[]'::jsonb,
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    ai_model_used VARCHAR(120) NOT NULL,
    is_ai_generated BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_career_roadmaps_user_id ON career_roadmaps(user_id);

CREATE TABLE IF NOT EXISTS roadmap_milestones (
    id SERIAL PRIMARY KEY,
    roadmap_id INTEGER NOT NULL REFERENCES career_roadmaps(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    phase_number INTEGER NOT NULL DEFAULT 1,
    phase_title VARCHAR(200) NOT NULL,
    title VARCHAR(255) NOT NULL,
    description TEXT NOT NULL,
    skills_covered JSONB NOT NULL DEFAULT '[]'::jsonb,
    recommended_projects JSONB NOT NULL DEFAULT '[]'::jsonb,
    estimated_hours INTEGER NOT NULL DEFAULT 10,
    week_label VARCHAR(80),
    is_completed BOOLEAN NOT NULL DEFAULT FALSE,
    is_custom BOOLEAN NOT NULL DEFAULT FALSE,
    completed_at TIMESTAMPTZ,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_roadmap_milestones_roadmap_id ON roadmap_milestones(roadmap_id);

CREATE TABLE IF NOT EXISTS learning_resources (
    id SERIAL PRIMARY KEY,
    milestone_id INTEGER REFERENCES roadmap_milestones(id) ON DELETE CASCADE,
    career_title VARCHAR(200),
    title VARCHAR(255) NOT NULL,
    provider VARCHAR(150) NOT NULL,
    url VARCHAR(512) NOT NULL,
    resource_type VARCHAR(60) NOT NULL DEFAULT 'documentation',
    is_verified BOOLEAN NOT NULL DEFAULT TRUE,
    is_free_verified BOOLEAN NOT NULL DEFAULT FALSE,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS job_listings (
    id SERIAL PRIMARY KEY,
    external_id VARCHAR(200),
    title VARCHAR(255) NOT NULL,
    company VARCHAR(200) NOT NULL,
    location VARCHAR(200) NOT NULL,
    job_type VARCHAR(60) NOT NULL DEFAULT 'full-time',
    experience_level VARCHAR(80) NOT NULL DEFAULT 'Fresher',
    required_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    eligibility TEXT,
    description TEXT NOT NULL,
    source VARCHAR(150) NOT NULL,
    is_demo BOOLEAN NOT NULL DEFAULT FALSE,
    published_at TIMESTAMPTZ,
    application_url VARCHAR(512) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_job_listings_external_id ON job_listings(external_id);

CREATE TABLE IF NOT EXISTS job_matches (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_listing_id INTEGER REFERENCES job_listings(id) ON DELETE SET NULL,
    target_title VARCHAR(255) NOT NULL,
    job_description_input TEXT NOT NULL,
    match_percentage DOUBLE PRECISION NOT NULL,
    matching_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    missing_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    eligibility_observations TEXT NOT NULL,
    improvement_suggestions JSONB NOT NULL DEFAULT '[]'::jsonb,
    matching_criteria_explanation TEXT NOT NULL,
    ai_model_used VARCHAR(120) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_job_matches_user_id ON job_matches(user_id);

CREATE TABLE IF NOT EXISTS saved_jobs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_listing_id INTEGER NOT NULL REFERENCES job_listings(id) ON DELETE CASCADE,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_saved_job UNIQUE (user_id, job_listing_id)
);

CREATE TABLE IF NOT EXISTS job_applications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    job_listing_id INTEGER REFERENCES job_listings(id) ON DELETE SET NULL,
    company VARCHAR(200) NOT NULL,
    position VARCHAR(255) NOT NULL,
    location VARCHAR(200),
    application_date DATE NOT NULL,
    job_url VARCHAR(512),
    status VARCHAR(40) NOT NULL DEFAULT 'Saved',
    interview_date TIMESTAMPTZ,
    notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_job_applications_user_id ON job_applications(user_id);

CREATE TABLE IF NOT EXISTS job_alerts (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    preferred_roles JSONB NOT NULL DEFAULT '[]'::jsonb,
    preferred_locations JSONB NOT NULL DEFAULT '[]'::jsonb,
    required_skills JSONB NOT NULL DEFAULT '[]'::jsonb,
    job_type VARCHAR(60),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    email_enabled BOOLEAN NOT NULL DEFAULT FALSE,
    last_checked_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS ai_conversations (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL DEFAULT 'New Career Chat',
    context_topic VARCHAR(120),
    language VARCHAR(20) NOT NULL DEFAULT 'en',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_ai_conversations_user_id ON ai_conversations(user_id);

CREATE TABLE IF NOT EXISTS chat_messages (
    id SERIAL PRIMARY KEY,
    conversation_id INTEGER NOT NULL REFERENCES ai_conversations(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    role VARCHAR(30) NOT NULL,
    content TEXT NOT NULL,
    model_used VARCHAR(120),
    is_ai_generated BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_chat_messages_conversation_id ON chat_messages(conversation_id);

CREATE TABLE IF NOT EXISTS mock_interviews (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    target_role VARCHAR(200) NOT NULL,
    experience_level VARCHAR(80) NOT NULL,
    interview_type VARCHAR(40) NOT NULL,
    difficulty VARCHAR(40) NOT NULL,
    status VARCHAR(40) NOT NULL DEFAULT 'in_progress',
    current_question_index INTEGER NOT NULL DEFAULT 1,
    total_questions INTEGER NOT NULL DEFAULT 5,
    average_score DOUBLE PRECISION,
    summary_feedback TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_mock_interviews_user_id ON mock_interviews(user_id);

CREATE TABLE IF NOT EXISTS interview_answers (
    id SERIAL PRIMARY KEY,
    interview_id INTEGER NOT NULL REFERENCES mock_interviews(id) ON DELETE CASCADE,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    question_number INTEGER NOT NULL,
    question_text TEXT NOT NULL,
    question_category VARCHAR(80) NOT NULL,
    user_answer TEXT,
    overall_score DOUBLE PRECISION,
    rubric_scores JSONB NOT NULL DEFAULT '{}'::jsonb,
    strengths JSONB NOT NULL DEFAULT '[]'::jsonb,
    weaknesses JSONB NOT NULL DEFAULT '[]'::jsonb,
    suggested_improvements JSONB NOT NULL DEFAULT '[]'::jsonb,
    stronger_example_answer TEXT,
    model_used VARCHAR(120),
    answered_at TIMESTAMPTZ,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_interview_answers_interview_id ON interview_answers(interview_id);

CREATE TABLE IF NOT EXISTS cover_letters (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    document_type VARCHAR(60) NOT NULL DEFAULT 'cover_letter',
    target_job_title VARCHAR(200) NOT NULL,
    company_name VARCHAR(200) NOT NULL,
    job_description TEXT,
    tone VARCHAR(60) NOT NULL DEFAULT 'Professional',
    subject_line VARCHAR(255),
    content TEXT NOT NULL,
    model_used VARCHAR(120) NOT NULL,
    is_ai_generated BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_cover_letters_user_id ON cover_letters(user_id);

CREATE TABLE IF NOT EXISTS github_analyses (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    github_username VARCHAR(120) NOT NULL,
    profile_url VARCHAR(255) NOT NULL,
    public_profile_data JSONB NOT NULL DEFAULT '{}'::jsonb,
    repositories_analyzed JSONB NOT NULL DEFAULT '[]'::jsonb,
    languages_breakdown JSONB NOT NULL DEFAULT '{}'::jsonb,
    readme_quality_summary JSONB NOT NULL DEFAULT '{}'::jsonb,
    portfolio_score DOUBLE PRECISION NOT NULL DEFAULT 0.0,
    ai_strengths JSONB NOT NULL DEFAULT '[]'::jsonb,
    ai_improvement_suggestions JSONB NOT NULL DEFAULT '[]'::jsonb,
    ai_project_recommendations JSONB NOT NULL DEFAULT '[]'::jsonb,
    missing_portfolio_elements JSONB NOT NULL DEFAULT '[]'::jsonb,
    career_relevance TEXT NOT NULL,
    model_used VARCHAR(120) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_github_analyses_user_id ON github_analyses(user_id);

CREATE TABLE IF NOT EXISTS notifications (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(200) NOT NULL,
    message TEXT NOT NULL,
    notification_type VARCHAR(60) NOT NULL DEFAULT 'system',
    link_url VARCHAR(255),
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
CREATE INDEX IF NOT EXISTS ix_notifications_user_id ON notifications(user_id);
