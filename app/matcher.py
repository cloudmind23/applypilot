"""
Scores a job listing against YOUR_PROFILE + resume using Claude.
Returns a 0-100 fit score and short reasoning -- this is what decides
whether a job makes it into your review queue.
"""
import json
from anthropic import Anthropic
from app.config import settings, YOUR_PROFILE

client = Anthropic(api_key=settings.anthropic_api_key)

SYSTEM_PROMPT = """You are a sharp, skeptical technical recruiter helping a \
candidate filter job listings. You are NOT trying to be encouraging -- you \
are trying to save the candidate's time by being honest about fit. Score \
generously for roles that match their actual signal words and seniority, \
and score harshly for roles that are a stretch, mismatched seniority, or \
clearly a different discipline wearing a similar title.

Respond ONLY with valid JSON, no markdown fences, no preamble:
{"fit_score": <0-100 integer>, "reasoning": "<1-2 sentence justification>"}
"""


def score_job(resume_text: str, job: dict) -> dict:
    user_prompt = f"""CANDIDATE PROFILE:
Target titles: {', '.join(YOUR_PROFILE['target_titles'])}
Must-have signals: {', '.join(YOUR_PROFILE['must_have_signals'])}
Nice-to-have signals: {', '.join(YOUR_PROFILE['nice_to_have_signals'])}
Seniority: {YOUR_PROFILE['seniority']}
Preferred locations: {', '.join(YOUR_PROFILE['locations'])}

RESUME:
{resume_text[:4000]}

JOB LISTING:
Title: {job['title']}
Company: {job['company']}
Location: {job['location']}
Description: {job['description_raw'][:3000]}

Score this job's fit for the candidate."""

    resp = client.messages.create(
        model=settings.model,
        max_tokens=300,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )
    raw = resp.content[0].text.strip()
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return {"fit_score": 0, "reasoning": f"parse error: {raw[:200]}"}
