"""
USAJobs Search API -- free, requires API key + your email as User-Agent.
Register: https://developer.usajobs.gov/apirequest/

Set USAJOBS_API_KEY and USAJOBS_USER_AGENT (your email) as env vars.
"""
import httpx
from datetime import datetime
from app.config import USAJOBS_API_KEY, USAJOBS_USER_AGENT


def fetch_usajobs(keyword: str, location: str = "", results_per_page: int = 25) -> list[dict]:
    if not USAJOBS_API_KEY:
        print("[usajobs] no API key set, skipping (free key: developer.usajobs.gov)")
        return []

    headers = {
        "Host": "data.usajobs.gov",
        "User-Agent": USAJOBS_USER_AGENT,
        "Authorization-Key": USAJOBS_API_KEY,
    }
    params = {"Keyword": keyword, "ResultsPerPage": results_per_page}
    if location:
        params["LocationName"] = location

    try:
        resp = httpx.get(
            "https://data.usajobs.gov/api/search",
            headers=headers, params=params, timeout=20,
        )
        resp.raise_for_status()
    except httpx.HTTPError as e:
        print(f"[usajobs] query '{keyword}' failed: {e}")
        return []

    jobs = []
    for item in resp.json().get("SearchResult", {}).get("SearchResultItems", []):
        d = item.get("MatchedObjectDescriptor", {})
        jobs.append({
            "source": "usajobs",
            "source_id": f"usajobs:{d.get('PositionID', item.get('MatchedObjectId'))}",
            "title": d.get("PositionTitle", ""),
            "company": d.get("OrganizationName", ""),
            "location": ", ".join(
                loc.get("LocationName", "")
                for loc in d.get("PositionLocation", [])
            ),
            "url": d.get("PositionURI", ""),
            "description_raw": d.get("UserArea", {}).get("Details", {}).get("JobSummary", ""),
            "posted_at": _parse_date(d.get("PublicationStartDate")),
        })
    return jobs


def _parse_date(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s)
    except ValueError:
        return None
