"""
Adzuna job search API -- free tier, requires app_id + app_key.
Register: https://developer.adzuna.com/
"""
import httpx
from datetime import datetime
from app.config import ADZUNA_APP_ID, ADZUNA_APP_KEY


def fetch_adzuna_jobs(keyword: str, location: str = "us", page: int = 1,
                       country: str = "us") -> list[dict]:
    if not ADZUNA_APP_ID or not ADZUNA_APP_KEY:
        print("[adzuna] no app_id/app_key set, skipping (free: developer.adzuna.com)")
        return []

    url = f"https://api.adzuna.com/v1/api/jobs/{country}/search/{page}"
    params = {
        "app_id": ADZUNA_APP_ID,
        "app_key": ADZUNA_APP_KEY,
        "what": keyword,
        "where": location,
        "results_per_page": 25,
        "content-type": "application/json",
    }
    try:
        resp = httpx.get(url, params=params, timeout=20)
        resp.raise_for_status()
    except httpx.HTTPError as e:
        print(f"[adzuna] query '{keyword}' failed: {e}")
        return []

    jobs = []
    for j in resp.json().get("results", []):
        jobs.append({
            "source": "adzuna",
            "source_id": f"adzuna:{j.get('id')}",
            "title": j.get("title", ""),
            "company": (j.get("company") or {}).get("display_name", ""),
            "location": (j.get("location") or {}).get("display_name", ""),
            "url": j.get("redirect_url", ""),
            "description_raw": j.get("description", ""),
            "posted_at": _parse_date(j.get("created")),
        })
    return jobs


def _parse_date(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
