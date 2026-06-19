"""
Lever public postings API.
No auth required. Docs: https://github.com/lever/postings-api
"""
import httpx
from datetime import datetime


def fetch_lever_jobs(board_token: str) -> list[dict]:
    url = f"https://api.lever.co/v0/postings/{board_token}?mode=json"
    try:
        resp = httpx.get(url, timeout=20)
        resp.raise_for_status()
    except httpx.HTTPError as e:
        print(f"[lever] {board_token} failed: {e}")
        return []

    jobs = []
    for j in resp.json():
        loc = j.get("categories", {}).get("location", "")
        jobs.append({
            "source": "lever",
            "source_id": f"lever:{board_token}:{j['id']}",
            "title": j.get("text", ""),
            "company": board_token,
            "location": loc,
            "url": j.get("hostedUrl", ""),
            "description_raw": j.get("descriptionPlain", j.get("description", "")),
            "posted_at": _parse_epoch(j.get("createdAt")),
        })
    return jobs


def _parse_epoch(ms):
    if not ms:
        return None
    try:
        return datetime.utcfromtimestamp(ms / 1000)
    except (TypeError, ValueError):
        return None
