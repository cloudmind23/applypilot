# ApplyPilot

An AI agent that finds jobs, scores them against your real profile, and
drafts tailored resume bullets + a cover letter for anything worth your
time -- so you review and click "apply" yourself instead of scrolling
job boards.

**What it does NOT do:** auto-submit applications, scrape LinkedIn/Indeed,
or touch CAPTCHAs. Sourcing is via legitimate public APIs (Greenhouse,
Lever, USAJobs, Adzuna) only.

## Setup

```bash
cd applypilot
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# edit .env: add your ANTHROPIC_API_KEY (required)
# add USAJOBS_API_KEY (free, big win for federal/TAM roles -- see link in .env.example)
# add ADZUNA_APP_ID / ADZUNA_APP_KEY (free, optional)

# paste your real resume text into data/resume.txt
```

Edit `app/config.py`:
- `YOUR_PROFILE` -- target titles, must-have signals, locations, seniority
- `GREENHOUSE_BOARDS` / `LEVER_BOARDS` -- add company board tokens for
  companies you specifically want surfaced (find the token in their
  careers page URL: `boards.greenhouse.io/<token>` or `jobs.lever.co/<token>`)

## Run

One-shot pipeline (fetch + score + draft):
```bash
python -m app.ingest
```

Dashboard (review queue, mark applied/skip):
```bash
uvicorn app.main:app --reload
# open http://localhost:8000
```

Hit "Refresh listings" in the dashboard to re-run the pipeline from the UI.

## How scoring works

`app/matcher.py` sends each job + your resume to Claude with an explicit
"be skeptical, not encouraging" instruction -- it's tuned to filter
noise, not flatter you. Only jobs scoring >= `fit_threshold` (default 70
in `app/config.py`) get tailored materials drafted, since drafting is
the expensive step.

## How tailoring works

`app/tailor.py` is explicitly instructed to never invent experience --
it only reframes/selects from what's actually in `data/resume.txt`. Always
read the draft before sending; treat it as a strong first pass, not a
final.

## Next steps to extend

- Add more `GREENHOUSE_BOARDS`/`LEVER_BOARDS` tokens for target companies
  (Booz Allen, AWS-adjacent federal contractors, etc. -- check if they're
  on Greenhouse/Lever first)
- Add a `scheduler.py` using APScheduler to auto-run `run_pipeline()`
  daily so the queue is fresh when you sit down
- Add email/Slack notification when a high-fit job lands
- Swap SQLite for Postgres if this grows past personal use
