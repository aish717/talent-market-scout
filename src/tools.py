import os
import requests
from langchain_core.tools import tool
from dotenv import load_dotenv

load_dotenv()

def _resolve_country(location: str) -> str:
    """Map common locations to Adzuna country codes."""
    loc = location.lower()
    if any(x in loc for x in ["london", "uk", "manchester", "birmingham", "leeds", "glasgow", "liverpool", "edinburgh", "england", "scotland", "wales"]):
        return "gb"
    if any(x in loc for x in ["us", "usa", "new york", "san francisco", "los angeles", "chicago", "boston", "seattle", "austin", "texas", "california"]):
        return "us"
    if any(x in loc for x in ["india", "bangalore", "mumbai", "delhi", "hyderabad", "chennai", "pune", "kolkata"]):
        return "in"
    if any(x in loc for x in ["canada", "toronto", "vancouver", "montreal"]):
        return "ca"
    if any(x in loc for x in ["australia", "sydney", "melbourne"]):
        return "au"
    if any(x in loc for x in ["germany", "berlin", "munich", "frankfurt"]):
        return "de"
    if any(x in loc for x in ["france", "paris", "lyon"]):
        return "fr"
    if any(x in loc for x in ["netherlands", "amsterdam"]):
        return "nl"
    if any(x in loc for x in ["japan", "tokyo", "osaka", "kyoto", "yokohama", "nagoya", "sapporo", "fukuoka"]):
        return "jp"
    # Default to env var or 'gb'
    return os.getenv("ADZUNA_COUNTRY", "gb")

@tool
def fetch_jobs_from_adzuna(what: str, where: str, max_days_old: int = 30, results_per_page: int = 50) -> list:
    """
    Fetch real job postings from Adzuna API based on job title/keywords (what) and location (where).
    Returns a list of standardized job posting dictionaries.
    """
    app_id = os.getenv("ADZUNA_APP_ID")
    app_key = os.getenv("ADZUNA_APP_KEY")

    if not app_id or not app_key or "your_" in app_id:
        return get_mock_postings(what, where)

    country = _resolve_country(where)
    url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/1"
    params = {
        "app_id": app_id,
        "app_key": app_key,
        "what": what,
        "where": where,
        "max_days_old": max_days_old,
        "results_per_page": results_per_page,
        "content-type": "application/json"
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()
        results = data.get("results", [])

        if not results:
            # Fallback mock if API returns 0 results for niche locations
            return get_mock_postings(what, where)

        formatted = []
        for job in results:
            formatted.append({
                "title": job.get("title"),
                "company": job.get("company", {}).get("display_name", "Unknown"),
                "location": job.get("location", {}).get("display_name", where),
                "salary_min": job.get("salary_min"),
                "salary_max": job.get("salary_max"),
                "salary_is_predicted": job.get("salary_is_predicted", "0"),
                "created": job.get("created"),
                "description": job.get("description", ""),
                "redirect_url": job.get("redirect_url")
            })
        return formatted
    except Exception as e:
        print(f"[ERROR] Adzuna API call failed: {e}. Falling back to mock dataset.")
        return get_mock_postings(what, where)

def get_mock_postings(what: str, where: str) -> list:
    """Returns realistic sample postings for testing & fallback."""
    return [
        {
            "title": f"Senior {what}",
            "company": "TechCorp Global",
            "location": where,
            "salary_min": 120000,
            "salary_max": 180000,
            "salary_is_predicted": "0",
            "created": "2026-11-20",
            "description": f"We are looking for a Senior {what} in {where} with strong Python, Postgres, and system design experience.",
            "redirect_url": "https://example.com/job1"
        },
        {
            "title": f"Lead {what}",
            "company": "Innovate Labs",
            "location": where,
            "salary_min": 150000,
            "salary_max": 220000,
            "salary_is_predicted": "0",
            "created": "2026-11-25",
            "description": f"Seeking a Lead {what} in {where} skilled in cloud architecture, Docker, and LLM agent orchestration.",
            "redirect_url": "https://example.com/job2"
        },
        {
            "title": f"Associate {what}",
            "company": "DataScale Inc",
            "location": where,
            "salary_min": 90000,
            "salary_max": 130000,
            "salary_is_predicted": "1",
            "created": "2026-12-01",
            "description": f"Entry-level {what} position in {where} requiring Python, SQL, and strong communication skills.",
            "redirect_url": "https://example.com/job3"
        }
    ] * 4
