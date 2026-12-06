import math
import re
from collections import Counter
from typing import Any, Dict, List, Optional, Tuple


SKILL_SYNONYMS = {
    "js": "javascript",
    "ts": "typescript",
    "reactjs": "react",
    "react.js": "react",
    "nextjs": "next.js",
    "nodejs": "node.js",
    "postgres": "postgresql",
    "ml": "machine learning",
    "dl": "deep learning",
    "ai": "artificial intelligence",
    "sklearn": "scikit-learn",
    "k8s": "kubernetes",
    "rest": "rest api",
    "restful api": "rest api",
    "powerbi": "power bi",
    "ui ux": "ui/ux",
}


def normalize_skill(skill: str) -> str:
    s = re.sub(r"\s+", " ", skill.strip().lower())
    return SKILL_SYNONYMS.get(s, s)


def normalize_skill_list(skills: List[str]) -> Dict[str, str]:
    """Maps normalized skill -> display label."""
    result: Dict[str, str] = {}
    for s in skills or []:
        if not s or not s.strip():
            continue
        norm = normalize_skill(s)
        if norm not in result:
            result[norm] = s.strip()
    return result


def tokenize(text: str) -> List[str]:
    return re.findall(r"[a-z0-9\+\#\.]{2,}", (text or "").lower())


def lexical_cosine_similarity(text_a: str, text_b: str) -> float:
    tokens_a = Counter(tokenize(text_a))
    tokens_b = Counter(tokenize(text_b))
    if not tokens_a or not tokens_b:
        return 0.0
    common = set(tokens_a.keys()) & set(tokens_b.keys())
    dot = sum(tokens_a[t] * tokens_b[t] for t in common)
    mag_a = math.sqrt(sum(v * v for v in tokens_a.values()))
    mag_b = math.sqrt(sum(v * v for v in tokens_b.values()))
    if mag_a == 0 or mag_b == 0:
        return 0.0
    return dot / (mag_a * mag_b)


def extract_keywords_from_jd(job_description: str, known_skills: List[str]) -> List[str]:
    lower_jd = (job_description or "").lower()
    found: List[str] = []
    for skill in known_skills:
        pattern = r"(?<![a-z0-9])" + re.escape(skill.lower()) + r"(?![a-z0-9])"
        if re.search(pattern, lower_jd):
            found.append(skill.title() if len(skill) > 3 else skill.upper())
    return list(dict.fromkeys(found))


def compute_transparent_ats_score(
    resume_text: str,
    parsed_sections: Dict[str, Any],
    target_role: Optional[str] = None,
    target_jd: Optional[str] = None,
    known_skills: Optional[List[str]] = None,
) -> Dict[str, Any]:
    """
    Transparent, rule-based ATS guidance score out of 100.
    Does not guarantee compatibility with any specific commercial ATS or interview selection.
    """
    tech_skills = parsed_sections.get("technical_skills", [])
    soft_skills = parsed_sections.get("soft_skills", [])
    education = parsed_sections.get("education", [])
    experience = parsed_sections.get("experience", [])
    projects = parsed_sections.get("projects", [])
    personal = parsed_sections.get("personal_details", {})
    word_count = parsed_sections.get("word_count", len(resume_text.split()))

    # 1. Relevant skills (25 pts)
    skills_score = min(25, len(tech_skills) * 2 + min(5, len(soft_skills)))

    # 2. Target role / JD keyword alignment (20 pts)
    missing_keywords: List[str] = []
    if target_jd and known_skills:
        jd_keywords = extract_keywords_from_jd(target_jd, known_skills)
        resume_norm = normalize_skill_list(tech_skills + soft_skills)
        matched = [kw for kw in jd_keywords if normalize_skill(kw) in resume_norm]
        missing_keywords = [kw for kw in jd_keywords if normalize_skill(kw) not in resume_norm]
        if jd_keywords:
            keyword_ratio = len(matched) / len(jd_keywords)
            keyword_score = round(keyword_ratio * 15 + lexical_cosine_similarity(resume_text, target_jd) * 5)
        else:
            keyword_score = round(lexical_cosine_similarity(resume_text, target_jd) * 20)
        keyword_score = max(0, min(20, keyword_score))
    elif target_role:
        role_sim = lexical_cosine_similarity(resume_text, target_role)
        keyword_score = min(20, 10 + round(role_sim * 25))
    else:
        keyword_score = 12 if len(tech_skills) >= 5 else 7

    # 3. Education (15 pts)
    edu_score = 15 if len(education) >= 2 else (10 if len(education) == 1 else 4)

    # 4. Experience / Internships (15 pts)
    exp_score = 15 if len(experience) >= 3 else (10 if len(experience) >= 1 else 5)

    # 5. Projects (15 pts)
    proj_score = 15 if len(projects) >= 3 else (10 if len(projects) >= 1 else 4)

    # 6. Structure & Readability (10 pts)
    structure_pts = 0
    if personal.get("email"):
        structure_pts += 2
    if personal.get("phone"):
        structure_pts += 2
    if 180 <= word_count <= 950:
        structure_pts += 4
    elif word_count >= 80:
        structure_pts += 2
    if len(parsed_sections.get("certifications", [])) > 0 or len(parsed_sections.get("achievements", [])) > 0:
        structure_pts += 2
    structure_score = min(10, structure_pts)

    total = max(0, min(100, skills_score + keyword_score + edu_score + exp_score + proj_score + structure_score))

    breakdown = {
        "relevant_skills": {"score": skills_score, "max": 25},
        "keyword_alignment": {"score": keyword_score, "max": 20},
        "education": {"score": edu_score, "max": 15},
        "experience": {"score": exp_score, "max": 15},
        "projects": {"score": proj_score, "max": 15},
        "structure_readability": {"score": structure_score, "max": 10},
    }

    methodology = (
        "ATS Guidance Score (0-100) is transparently computed from 6 weighted dimensions: "
        "Relevant Skills (25 pts), Target Role/JD Keyword Alignment (20 pts), Education Section (15 pts), "
        "Work/Internship Experience (15 pts), Projects (15 pts), and Structure & Contact Readability (10 pts). "
        "This score is educational guidance only and does not guarantee compatibility with every ATS platform or interview selection."
    )

    return {
        "ats_score": total,
        "ats_breakdown": breakdown,
        "missing_keywords": missing_keywords,
        "score_methodology": methodology,
    }


def compute_skill_gap(
    user_skills: List[str],
    required_skills: List[str],
    recommended_nice_to_have: Optional[List[str]] = None,
) -> Dict[str, Any]:
    user_norm = normalize_skill_list(user_skills)
    req_norm = normalize_skill_list(required_skills)
    nice_norm = normalize_skill_list(recommended_nice_to_have or [])

    existing = []
    missing = []
    needs_improvement = []

    for norm_key, display in req_norm.items():
        if norm_key in user_norm:
            existing.append(display)
        else:
            missing.append(display)

    for norm_key, display in nice_norm.items():
        if norm_key not in req_norm:
            if norm_key in user_norm:
                needs_improvement.append(f"{display} (deepen practical mastery)")
            else:
                needs_improvement.append(display)

    readiness_pct = round((len(existing) / max(1, len(req_norm))) * 100, 1)

    return {
        "existing_skills": existing,
        "missing_skills": missing,
        "needs_improvement": needs_improvement,
        "readiness_percentage": readiness_pct,
    }


def compute_job_match(
    user_skills: List[str],
    resume_text: str,
    job_required_skills: List[str],
    job_description: str,
    user_experience_level: str = "Fresher / Student",
) -> Tuple[float, List[str], List[str], str, str]:
    user_norm = normalize_skill_list(user_skills)
    req_norm = normalize_skill_list(job_required_skills)

    matching = [disp for norm, disp in req_norm.items() if norm in user_norm]
    missing = [disp for norm, disp in req_norm.items() if norm not in user_norm]

    skill_ratio = len(matching) / max(1, len(req_norm))
    text_sim = lexical_cosine_similarity(
        f"{' '.join(user_skills)} {resume_text}",
        f"{' '.join(job_required_skills)} {job_description}",
    )
    match_pct = round(min(100.0, (skill_ratio * 75.0) + (min(1.0, text_sim * 2.5) * 25.0)), 1)

    jd_lower = job_description.lower()
    if any(term in jd_lower for term in ["5+ years", "senior", "lead", "principal"]) and "fresher" in user_experience_level.lower():
        eligibility_obs = "Role mentions senior experience requirements; verify fresher/entry-level flexibility before applying."
    elif any(term in jd_lower for term in ["fresher", "intern", "entry", "graduate", "0-1", "0-2"]):
        eligibility_obs = "Role aligns with fresher/student or entry-level eligibility criteria."
    else:
        eligibility_obs = f"Review exact degree/year requirements against your current profile ({user_experience_level})."

    criteria = (
        f"Match score ({match_pct}%) combines Required Skill Overlap (75% weight: {len(matching)}/{max(1, len(req_norm))} skills matched) "
        f"and Lexical Profile/Resume-to-JD Similarity (25% weight). Treated strictly as guidance, not a hiring guarantee."
    )
    return match_pct, matching, missing, eligibility_obs, criteria
