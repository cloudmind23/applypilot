"""
RemoteOK public JSON API. No auth required.
Good for remote-friendly tech roles. https://remoteok.com/api
"""
import httpx
from datetime import datetime


def fetch_remoteok_jobs(tag: str = "") -> list[dict]:
    url = "https://remoteok.com/api"
    if tag:
        url += f"?tags={tag}"

    headers = {"User-Agent": "ApplyPilot/1.0 (personal job search tool)"}
    try:
        resp = httpx.get(url, headers=headers, timeout=20)
        resp.raise_for_status()
    except httpx.HTTPError as e:
        print(f"[remoteok] failed: {e}")
        return []

    data = resp.json()
    # First item is a legal/metadata notice, not a job -- skip it
    listings = [d for d in data if isinstance(d, dict) and d.get("id")]

    jobs = []
    for j in listings:
        jobs.append({
            "source": "remoteok",
            "source_id": f"remoteok:{j.get('id')}",
            "title": j.get("position", ""),
            "company": j.get("company", ""),
            "location": j.get("location", "Remote"),
            "url": j.get("url", ""),
            "description_raw": j.get("description", ""),
            "posted_at": _parse_epoch(j.get("epoch")),
        })
    return jobs


def _parse_epoch(s):
    if not s:
        return None
    try:
        return datetime.utcfromtimestamp(int(s))
    except (TypeError, ValueError):
        return None
