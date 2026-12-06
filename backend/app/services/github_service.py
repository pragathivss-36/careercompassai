import re
from collections import Counter
from typing import Any, Dict, List, Tuple
import httpx

from app.core.config import get_settings

settings = get_settings()


def parse_github_username(raw_input: str) -> str:
    cleaned = raw_input.strip().rstrip("/")
    match = re.search(r"github\.com/([A-Za-z0-9-]+)", cleaned, re.IGNORECASE)
    if match:
        return match.group(1)
    # Strip @ if provided
    username = cleaned.lstrip("@").split("/")[0]
    if not re.match(r"^[A-Za-z0-9-]{1,39}$", username):
        raise ValueError("Invalid GitHub username or profile URL.")
    return username


async def fetch_public_github_profile(username: str) -> Tuple[Dict[str, Any], List[Dict[str, Any]], Dict[str, int], Dict[str, Any]]:
    """
    Fetches ONLY publicly available GitHub REST API data.
    Never claims access to private repositories.
    """
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "CareerCompassAI-PortfolioAnalyzer",
    }
    if settings.GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {settings.GITHUB_TOKEN}"

    async with httpx.AsyncClient(timeout=15) as client:
        user_resp = await client.get(f"https://api.github.com/users/{username}", headers=headers)
        if user_resp.status_code == 404:
            raise ValueError(f"GitHub user '{username}' was not found.")
        if user_resp.status_code == 403:
            raise RuntimeError("GitHub public API rate limit reached. Try again later or configure GITHUB_TOKEN.")
        if user_resp.status_code >= 400:
            raise RuntimeError(f"GitHub API returned HTTP {user_resp.status_code}.")

        user_data = user_resp.json()
        repos_resp = await client.get(
            f"https://api.github.com/users/{username}/repos?sort=updated&per_page=15&type=owner",
            headers=headers,
        )
        repos_raw = repos_resp.json() if repos_resp.status_code == 200 else []

        # Inspect top 6 non-fork repos for README quality
        analyzed_repos: List[Dict[str, Any]] = []
        lang_counter: Counter = Counter()
        readme_present = 0
        detailed_readme = 0

        non_fork_repos = [r for r in repos_raw if not r.get("fork")]
        target_repos = non_fork_repos[:8] if non_fork_repos else repos_raw[:8]

        for idx, repo in enumerate(target_repos):
            lang = repo.get("language") or "Unspecified"
            if lang != "Unspecified":
                lang_counter[lang] += 1

            has_readme = False
            readme_length = 0
            if idx < 5:
                try:
                    rd = await client.get(
                        f"https://api.github.com/repos/{username}/{repo['name']}/readme",
                        headers=headers,
                    )
                    if rd.status_code == 200:
                        has_readme = True
                        readme_length = int(rd.json().get("size", 0))
                        readme_present += 1
                        if readme_length >= 500:
                            detailed_readme += 1
                except Exception:
                    pass

            analyzed_repos.append(
                {
                    "name": repo.get("name"),
                    "html_url": repo.get("html_url"),
                    "description": repo.get("description"),
                    "language": lang,
                    "stargazers_count": repo.get("stargazers_count", 0),
                    "forks_count": repo.get("forks_count", 0),
                    "updated_at": repo.get("updated_at"),
                    "has_readme": has_readme if idx < 5 else None,
                    "readme_bytes": readme_length if idx < 5 else None,
                    "topics": repo.get("topics", []),
                }
            )

    public_profile = {
        "login": user_data.get("login"),
        "name": user_data.get("name"),
        "bio": user_data.get("bio"),
        "public_repos": user_data.get("public_repos", 0),
        "followers": user_data.get("followers", 0),
        "following": user_data.get("following", 0),
        "company": user_data.get("company"),
        "location": user_data.get("location"),
        "blog": user_data.get("blog"),
        "avatar_url": user_data.get("avatar_url"),
        "created_at": user_data.get("created_at"),
        "note": "Only public GitHub API data is inspected; private repositories are never accessed.",
    }

    readme_summary = {
        "sampled_repositories": min(5, len(target_repos)),
        "repos_with_readme": readme_present,
        "repos_with_detailed_readme": detailed_readme,
        "repos_with_description": sum(1 for r in analyzed_repos if r.get("description")),
    }

    return public_profile, analyzed_repos, dict(lang_counter), readme_summary
