"""
Greenhouse public job board API.
No auth required. Docs: https://developers.greenhouse.io/job-board.html
"""
import httpx
from datetime import datetime


def fetch_greenhouse_jobs(board_token: str) -> list[dict]:
    url = f"https://boards-api.greenhouse.io/v1/boards/{board_token}/jobs?content=true"
    try:
        resp = httpx.get(url, timeout=20)
        resp.raise_for_status()
    except httpx.HTTPError as e:
        print(f"[greenhouse] {board_token} failed: {e}")
        return []

    jobs = []
    for j in resp.json().get("jobs", []):
        jobs.append({
            "source": "greenhouse",
            "source_id": f"greenhouse:{board_token}:{j['id']}",
            "title": j.get("title", ""),
            "company": board_token,
            "location": (j.get("location") or {}).get("name", ""),
            "url": j.get("absolute_url", ""),
            "description_raw": j.get("content", ""),
            "posted_at": _parse_date(j.get("updated_at")),
        })
    return jobs


def _parse_date(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
