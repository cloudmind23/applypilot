"""
Generates tailored resume bullets + a cover letter draft for a job that
cleared the fit threshold. Grounded strictly in the candidate's real
resume content -- explicitly instructed not to invent experience.
"""
from anthropic import Anthropic
from app.config import settings, YOUR_PROFILE

client = Anthropic(api_key=settings.anthropic_api_key)

SYSTEM_PROMPT = """You write tailored job application materials. You NEVER \
invent experience, skills, employers, or accomplishments that aren't in \
the candidate's resume. You select and reframe what's already true to \
match the job description -- you do not fabricate.

Output two sections separated by "---COVER LETTER---":
1. A bullet list of 5-8 tailored resume bullets, pulled and rephrased from \
   the candidate's real resume content, emphasizing what matches this JD.
2. A concise, specific cover letter (under 300 words, no generic filler \
   like "I am writing to express my interest"). It should open with a \
   concrete hook tied to the company/role, reference 1-2 real \
   accomplishments, and close with a direct ask.
"""


def draft_application(resume_text: str, job: dict) -> dict:
    user_prompt = f"""CANDIDATE PROFILE:
Target seniority: {YOUR_PROFILE['seniority']}

FULL RESUME (ground truth -- do not go beyond this):
{resume_text}

TARGET JOB:
Title: {job['title']}
Company: {job['company']}
Description: {job['description_raw'][:3000]}

Draft the tailored resume bullets and cover letter."""

    resp = client.messages.create(
        model=settings.model,
        max_tokens=1500,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": user_prompt}],
    )
    text = resp.content[0].text
    if "---COVER LETTER---" in text:
        bullets, cover = text.split("---COVER LETTER---", 1)
    else:
        bullets, cover = text, ""
    return {
        "tailored_resume_bullets": bullets.strip(),
        "cover_letter": cover.strip(),
    }
