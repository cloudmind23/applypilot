from datetime import datetime
from fastapi import FastAPI, Request, Depends
from fastapi.responses import RedirectResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session
from sqlalchemy import desc

from app.models import init_db, get_db, Job
from app.ingest import run_pipeline

app = FastAPI(title="ApplyPilot")
templates = Jinja2Templates(directory="app/templates")
app.mount("/static", StaticFiles(directory="app/static"), name="static")


@app.on_event("startup")
def startup():
    init_db()


@app.get("/")
def dashboard(request: Request, db: Session = Depends(get_db)):
    queue = (
        db.query(Job)
        .filter(Job.drafted == True, Job.status == "new")
        .order_by(desc(Job.fit_score))
        .all()
    )
    applied = db.query(Job).filter(Job.status == "applied").count()
    skipped = db.query(Job).filter(Job.status == "skipped").count()
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "queue": queue,
        "applied_count": applied,
        "skipped_count": skipped,
        "queue_count": len(queue),
    })


@app.post("/jobs/{job_id}/mark-applied")
def mark_applied(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).get(job_id)
    if job:
        job.status = "applied"
        job.applied_at = datetime.utcnow()
        db.commit()
    return RedirectResponse(url="/", status_code=303)


@app.post("/jobs/{job_id}/skip")
def skip_job(job_id: int, db: Session = Depends(get_db)):
    job = db.query(Job).get(job_id)
    if job:
        job.status = "skipped"
        db.commit()
    return RedirectResponse(url="/", status_code=303)


@app.post("/refresh")
def refresh():
    run_pipeline()
    return RedirectResponse(url="/", status_code=303)
