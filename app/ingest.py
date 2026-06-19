"""
The pipeline: fetch from all sources -> dedup against DB -> score fit ->
draft materials for anything above threshold.

Run manually with `python -m app.ingest`, or let the scheduler in
main.py trigger it on a timer.
"""
from datetime import datetime, timedelta, timezone
from sqlalchemy.orm import Session

from app.config import (
    settings, GREENHOUSE_BOARDS, LEVER_BOARDS, WORKABLE_BOARDS,
    ASHBY_BOARDS, REMOTEOK_TAGS, YOUR_PROFILE,
)
from app.models import SessionLocal, Job, init_db
from app.sources.greenhouse import fetch_greenhouse_jobs
from app.sources.lever import fetch_lever_jobs
from app.sources.usajobs import fetch_usajobs
from app.sources.adzuna import fetch_adzuna_jobs
from app.sources.workable import fetch_workable_jobs
from app.sources.ashby import fetch_ashby_jobs
from app.sources.remoteok import fetch_remoteok_jobs
from app.matcher import score_job
from app.tailor import draft_application


def load_resume_text() -> str:
    try:
        with open("data/resume.txt", "r") as f:
            content = f.read().strip()
        if not content:
            raise ValueError
        return content
    except (FileNotFoundError, ValueError):
        raise RuntimeError(
            "data/resume.txt is empty or missing. Paste your resume text "
            "in there before running ingest."
        )


def fetch_all_jobs() -> list[dict]:
    jobs = []
    for token in GREENHOUSE_BOARDS:
        jobs.extend(fetch_greenhouse_jobs(token))
    for token in LEVER_BOARDS:
        jobs.extend(fetch_lever_jobs(token))
    for token in WORKABLE_BOARDS:
        jobs.extend(fetch_workable_jobs(token))
    for token in ASHBY_BOARDS:
        jobs.extend(fetch_ashby_jobs(token))
    for tag in REMOTEOK_TAGS:
        jobs.extend(fetch_remoteok_jobs(tag))
    for title in YOUR_PROFILE["target_titles"]:
        jobs.extend(fetch_usajobs(title))
        jobs.extend(fetch_adzuna_jobs(title, location="Washington DC"))
    return jobs


def save_new_jobs(db: Session, jobs: list[dict]) -> list[Job]:
    new_rows = []
    seen: set[str] = set()
    for j in jobs:
        sid = j["source_id"]
        if sid in seen:
            continue
        seen.add(sid)
        exists = db.query(Job).filter(Job.source_id == sid).first()
        if exists:
            continue
        row = Job(**j)
        db.add(row)
        new_rows.append(row)
    db.commit()
    for row in new_rows:
        db.refresh(row)
    return new_rows


def run_pipeline():
    init_db()
    resume_text = load_resume_text()
    db = SessionLocal()

    print("Fetching listings...")
    raw_jobs = fetch_all_jobs()
    print(f"  pulled {len(raw_jobs)} raw listings")

    new_jobs = save_new_jobs(db, raw_jobs)
    print(f"  {len(new_jobs)} are new")

    cutoff = datetime.now(timezone.utc) - timedelta(days=settings.max_listing_age_days)
    to_score = [
        j for j in new_jobs
        if j.posted_at is None or j.posted_at >= cutoff
    ]

    for job in to_score:
        result = score_job(resume_text, job.__dict__)
        job.fit_score = result.get("fit_score", 0)
        job.fit_reasoning = result.get("reasoning", "")
        job.scored = True
        db.commit()

        if job.fit_score >= settings.fit_threshold:
            print(f"  [{job.fit_score}] {job.title} @ {job.company} -> drafting...")
            draft = draft_application(resume_text, job.__dict__)
            job.tailored_resume_bullets = draft["tailored_resume_bullets"]
            job.cover_letter = draft["cover_letter"]
            job.drafted = True
            db.commit()

    db.close()
    print("Done.")


if __name__ == "__main__":
    run_pipeline()
