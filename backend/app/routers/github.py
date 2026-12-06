from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.portfolio import GitHubAnalysis
from app.models.user import User, UserProfile
from app.schemas.portfolio import GitHubAnalyzeRequest
from app.services.ai_service import OpenRouterAIError, ai_service
from app.services.github_service import fetch_public_github_profile, parse_github_username

router = APIRouter(prefix="/api/github", tags=["GitHub & Portfolio Analyzer"])


@router.get("/history")
def list_github_analyses(current_user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    rows = (
        db.query(GitHubAnalysis)
        .filter(GitHubAnalysis.user_id == current_user.id)
        .order_by(GitHubAnalysis.created_at.desc())
        .all()
    )
    return [
        {
            "id": g.id,
            "github_username": g.github_username,
            "profile_url": g.profile_url,
            "public_profile_data": g.public_profile_data,
            "repositories_analyzed": g.repositories_analyzed,
            "languages_breakdown": g.languages_breakdown,
            "readme_quality_summary": g.readme_quality_summary,
            "portfolio_score": g.portfolio_score,
            "ai_strengths": g.ai_strengths,
            "ai_improvement_suggestions": g.ai_improvement_suggestions,
            "ai_project_recommendations": g.ai_project_recommendations,
            "missing_portfolio_elements": g.missing_portfolio_elements,
            "career_relevance": g.career_relevance,
            "model_used": g.model_used,
            "created_at": g.created_at,
        }
        for g in rows
    ]


@router.post("/analyze")
async def analyze_github_portfolio(
    payload: GitHubAnalyzeRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    try:
        username = parse_github_username(payload.github_input)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    try:
        public_profile, repos, languages, readme_summary = await fetch_public_github_profile(username)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    profile = db.query(UserProfile).filter(UserProfile.user_id == current_user.id).first()
    target_role = payload.target_role or (
        profile.preferred_job_roles[0] if profile and profile.preferred_job_roles else "Software / AI Engineer"
    )

    # Transparent portfolio score based on public GitHub metrics
    repo_pts = min(30, public_profile["public_repos"] * 3)
    lang_pts = min(20, len(languages) * 6)
    readme_pts = min(30, readme_summary["repos_with_readme"] * 4 + readme_summary["repos_with_detailed_readme"] * 3)
    desc_pts = min(20, readme_summary["repos_with_description"] * 3)
    portfolio_score = float(min(100, repo_pts + lang_pts + readme_pts + desc_pts))

    ai_strengths = [
        f"Publicly hosts {public_profile['public_repos']} repositories across {len(languages)} languages ({', '.join(languages.keys()) or 'N/A'})."
    ]
    ai_suggestions = [
        "Ensure your top 3 pinned repositories include architecture diagrams, setup commands, and live demo screenshots in README.md."
    ]
    ai_projects = [
        f"Build and publish an end-to-end capstone repository tailored to {target_role} with unit tests and CI workflow."
    ]
    missing_elements = []
    if not public_profile.get("bio"):
        missing_elements.append("GitHub profile bio summarizing your focus & skills")
    if readme_summary["repos_with_detailed_readme"] < 2:
        missing_elements.append("Detailed README documentation (>=500 bytes) in flagship repositories")
    if readme_summary["repos_with_description"] < len(repos):
        missing_elements.append("Repository descriptions on all public projects")

    career_relevance = (
        f"Public repositories show alignment with {', '.join(languages.keys()) or 'general programming'} "
        f"towards {target_role}."
    )
    model_used = "github-rest-api + deterministic-heuristic"

    if ai_service.is_configured:
        system_prompt = (
            "You are a technical portfolio reviewer. Analyze ONLY the provided public GitHub data. "
            "Never claim to have inspected private repositories. Clearly base insights on public repositories, languages, and README summary. "
            "Return JSON: {\"ai_strengths\": [string], \"ai_improvement_suggestions\": [string], "
            "\"ai_project_recommendations\": [string], \"missing_portfolio_elements\": [string], \"career_relevance\": string}"
        )
        user_prompt = (
            f"Target Role: {target_role}\n"
            f"Public Profile: {public_profile}\n"
            f"Languages Breakdown: {languages}\n"
            f"README Summary: {readme_summary}\n"
            f"Top Public Repos: {repos[:6]}"
        )
        try:
            ai_json, used_model, _ = await ai_service.generate_json(
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                required_keys=["ai_strengths", "ai_improvement_suggestions", "career_relevance"],
            )
            model_used = f"github-rest-api + {used_model}"
            ai_strengths = [str(x) for x in (ai_json.get("ai_strengths") or ai_strengths)][:6]
            ai_suggestions = [str(x) for x in (ai_json.get("ai_improvement_suggestions") or ai_suggestions)][:6]
            ai_projects = [str(x) for x in (ai_json.get("ai_project_recommendations") or ai_projects)][:5]
            missing_elements = [str(x) for x in (ai_json.get("missing_portfolio_elements") or missing_elements)][:6]
            career_relevance = str(ai_json.get("career_relevance") or career_relevance)
        except OpenRouterAIError:
            pass

    record = GitHubAnalysis(
        user_id=current_user.id,
        github_username=username,
        profile_url=f"https://github.com/{username}",
        public_profile_data=public_profile,
        repositories_analyzed=repos,
        languages_breakdown=languages,
        readme_quality_summary=readme_summary,
        portfolio_score=portfolio_score,
        ai_strengths=ai_strengths,
        ai_improvement_suggestions=ai_suggestions,
        ai_project_recommendations=ai_projects,
        missing_portfolio_elements=missing_elements,
        career_relevance=career_relevance,
        model_used=model_used,
    )
    db.add(record)
    if profile and not profile.github_username:
        profile.github_username = username
    db.commit()
    db.refresh(record)

    return {
        "id": record.id,
        "github_username": record.github_username,
        "profile_url": record.profile_url,
        "public_profile_data": record.public_profile_data,
        "repositories_analyzed": record.repositories_analyzed,
        "languages_breakdown": record.languages_breakdown,
        "readme_quality_summary": record.readme_quality_summary,
        "portfolio_score": record.portfolio_score,
        "ai_strengths": record.ai_strengths,
        "ai_improvement_suggestions": record.ai_improvement_suggestions,
        "ai_project_recommendations": record.ai_project_recommendations,
        "missing_portfolio_elements": record.missing_portfolio_elements,
        "career_relevance": record.career_relevance,
        "model_used": record.model_used,
        "created_at": record.created_at,
    }
