"""
ApplyPilot config.

Fill in YOUR_PROFILE below once -- everything downstream (matching,
tailoring) reads from this. Resume text lives in data/resume.txt.
"""
import os
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    anthropic_api_key: str = ""
    database_url: str = "sqlite:///./data/applypilot.db"
    model: str = "claude-sonnet-4-6"

    # Minimum fit score (0-100) for a job to make it into the review queue
    fit_threshold: int = 70

    # How many days back to consider a listing "fresh"
    max_listing_age_days: int = 14


settings = Settings()

# --- Your search profile -----------------------------------------------
# Edit this freely. The matcher/tailor agents use this as ground truth
# for what counts as a good fit -- keep it specific, not generic.

YOUR_PROFILE = {
    "target_titles": [
        "Technical Account Manager",
        "Solutions Engineer",
        "Customer Solutions Engineer",
        "Cloud Engineer",
        "Platform Engineer",
        "DevOps Engineer",
        "Site Reliability Engineer",
        "DevSecOps Engineer",
    ],
    "must_have_signals": [
        "Kubernetes", "AWS", "GovCloud", "GitOps", "ArgoCD",
        "compliance", "FedRAMP", "IL4", "IL5", "DoD", "federal",
    ],
    "nice_to_have_signals": [
        "AI", "LLM", "RAG", "agentic", "Terraform", "observability",
    ],
    "locations": [
        "Sterling, VA", "Arlington, VA", "Washington, DC",
        "Remote (US)", "DC Metro",
    ],
    "exclude_companies": [],  # add companies you never want surfaced
    "seniority": "mid-senior, 5+ years",
    "clearance": "none currently, eligible/willing to obtain",
}

# --- Companies to pull from ATS APIs directly ---------------------------
# Greenhouse and Lever expose free public job boards per company.
# Add company "board tokens" you care about (find via their careers page
# URL, e.g. boards.greenhouse.io/<token> or jobs.lever.co/<token>).

GREENHOUSE_BOARDS = [
    "okta",
    "hashicorp",
    "circleci",
    "scaleai",
    "axon",
    "andurilindustries",
]

LEVER_BOARDS = [
    "palantir",
]

# Workable -- free, per-company token from apply.workable.com/<token>
WORKABLE_BOARDS = [
    # add tokens as you find target companies on Workable
]

# Ashby -- free, per-company token from jobs.ashbyhq.com/<token>
ASHBY_BOARDS = [
    # add tokens as you find target companies on Ashby
]

# RemoteOK -- no token needed, optionally filter by tag (e.g. "devops")
REMOTEOK_TAGS = ["devops", "kubernetes", "cloud"]

# Note: Booz Allen Hamilton and many large federal contractors run on
# Workday, which doesn't expose a clean public job-search API the way
# Greenhouse/Lever/Workable/Ashby do. Worth checking those career pages
# manually on a cadence, or we can revisit with a Workday-specific
# approach later if it becomes a priority.

# USAJOBS requires a free API key + user agent (your email).
# https://developer.usajobs.gov/apirequest/
USAJOBS_API_KEY = os.getenv("USAJOBS_API_KEY", "")
USAJOBS_USER_AGENT = os.getenv("USAJOBS_USER_AGENT", "")

# Adzuna requires a free app_id + app_key. https://developer.adzuna.com/
ADZUNA_APP_ID = os.getenv("ADZUNA_APP_ID", "")
ADZUNA_APP_KEY = os.getenv("ADZUNA_APP_KEY", "")
