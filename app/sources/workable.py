"""
Workable public job board widget API. No auth required, per-company token.
Find the token in the company's careers URL: apply.workable.com/<token>/
"""
import httpx
from datetime import datetime


def fetch_workable_jobs(account_subdomain: str) -> list[dict]:
    url = f"https://apply.workable.com/api/v1/widget/accounts/{account_subdomain}?details=true"
    try:
        resp = httpx.get(url, timeout=20)
        resp.raise_for_status()
    except httpx.HTTPError as e:
        print(f"[workable] {account_subdomain} failed: {e}")
        return []

    jobs = []
    for j in resp.json().get("jobs", []):
        jobs.append({
            "source": "workable",
            "source_id": f"workable:{account_subdomain}:{j.get('shortcode', j.get('id'))}",
            "title": j.get("title", ""),
            "company": account_subdomain,
            "location": j.get("location", {}).get("location_str", "")
                        if isinstance(j.get("location"), dict) else "",
            "url": j.get("url", ""),
            "description_raw": j.get("description", "") or j.get("full_description", ""),
            "posted_at": _parse_date(j.get("published_on") or j.get("created_at")),
        })
    return jobs


def _parse_date(s):
    if not s:
        return None
    try:
        return datetime.fromisoformat(s.replace("Z", "+00:00"))
    except ValueError:
        return None
