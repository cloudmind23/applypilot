"""
Ashby public Job Board API. No auth required, per-company token.
Docs: https://developers.ashbyhq.com/docs/job-board-api
Find the token in the company's careers URL: jobs.ashbyhq.com/<token>
"""
import httpx
from datetime import datetime


def fetch_ashby_jobs(board_name: str) -> list[dict]:
    url = f"https://api.ashbyhq.com/posting-api/job-board/{board_name}"
    try:
        resp = httpx.get(url, timeout=20)
        resp.raise_for_status()
    except httpx.HTTPError as e:
        print(f"[ashby] {board_name} failed: {e}")
        return []

    jobs = []
    for j in resp.json().get("jobs", []):
        loc = j.get("location", "") or j.get("address", {}).get("postalAddress", {}).get("addressLocality", "")
        jobs.append({
            "source": "ashby",
            "source_id": f"ashby:{board_name}:{j.get('id')}",
            "title": j.get("title", ""),
            "company": board_name,
            "location": loc,
            "url": j.get("jobUrl", j.get("applyUrl", "")),
            "description_raw": j.get("descriptionPlain", j.get("description", "")),
            "posted_at": _parse_date(j.get("publishedAt")),
        })
    return jobs


def _parse_date(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
