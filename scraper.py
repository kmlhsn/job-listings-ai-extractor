"""
========================================================
 💼 Job Listings Scraper + AI Skill Extractor
 Author  : Your Name
 Version : 1.0.0
 Source  : remoteok.com (public job board, no login needed)
 Purpose : Scrape remote job listings and use AI (Claude API)
           to extract required skills, seniority level, and
           a one-line summary from each job description.
========================================================

 HOW IT WORKS:
  1. Scrapes job listings from remoteok.com
  2. For each job, sends the description to Claude AI
  3. Claude extracts: skills, seniority, summary
  4. All data is saved to CSV + JSON

 REQUIREMENTS:
  pip install -r requirements.txt
  Set your API key: export ANTHROPIC_API_KEY=your_key_here
========================================================
"""

import os
import re
import json
import time
import logging
import requests
import pandas as pd
from pathlib import Path
from dataclasses import dataclass, asdict, field
from typing import Optional
import anthropic

# ── Logging ────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
log = logging.getLogger(__name__)

# ── Config ─────────────────────────────────────────────
JOBS_URL   = "https://remoteok.com/api"
DELAY      = 2.0
OUTPUT_DIR = Path("output")
MAX_JOBS   = 20          # keep low for demo; increase for real use
HEADERS    = {
    "User-Agent": "Mozilla/5.0 (JobScraper/1.0)",
    "Accept"    : "application/json",
}

# ── AI Client ──────────────────────────────────────────
ai_client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))


# ── Data Models ────────────────────────────────────────
@dataclass
class AIAnalysis:
    skills    : list[str] = field(default_factory=list)
    seniority : str       = "Unknown"
    summary   : str       = ""


@dataclass
class Job:
    id          : str
    title       : str
    company     : str
    location    : str
    salary      : str
    tags        : list[str]
    date        : str
    url         : str
    description : str
    # AI-enriched fields
    ai_skills   : list[str] = field(default_factory=list)
    ai_seniority: str       = ""
    ai_summary  : str       = ""


# ── Scraper ────────────────────────────────────────────
def fetch_jobs() -> list[dict]:
    """Fetch raw job data from remoteok.com public API."""
    log.info(f"Fetching jobs from {JOBS_URL} ...")
    try:
        resp = requests.get(JOBS_URL, headers=HEADERS, timeout=15)
        resp.raise_for_status()
        data = resp.json()
        # First item is a legal notice dict — skip it
        jobs = [j for j in data if isinstance(j, dict) and "id" in j]
        log.info(f"Fetched {len(jobs)} raw job listings")
        return jobs
    except Exception as e:
        log.error(f"Failed to fetch jobs: {e}")
        return []


def parse_job(raw: dict) -> Job:
    """Convert raw API dict into a clean Job dataclass."""
    return Job(
        id          = str(raw.get("id", "")),
        title       = raw.get("position", "N/A"),
        company     = raw.get("company", "N/A"),
        location    = raw.get("location", "Remote"),
        salary      = raw.get("salary", "Not specified"),
        tags        = raw.get("tags", []),
        date        = raw.get("date", ""),
        url         = raw.get("url", ""),
        description = re.sub(r"<[^>]+>", " ", raw.get("description", "")),
    )


# ── AI Enrichment ──────────────────────────────────────
def analyse_with_ai(job: Job) -> AIAnalysis:
    """
    Send job description to Claude AI and extract structured insights.
    Returns an AIAnalysis dataclass.
    """
    if not job.description.strip():
        return AIAnalysis()

    prompt = f"""
You are a job market analyst. Analyse this job posting and respond ONLY with a JSON object.

Job Title: {job.title}
Company: {job.company}
Description: {job.description[:1500]}

Respond with ONLY this JSON (no extra text, no markdown):
{{
  "skills": ["skill1", "skill2", "skill3"],
  "seniority": "Junior | Mid | Senior | Lead | Not specified",
  "summary": "One clear sentence describing what this role does."
}}
"""
    try:
        message = ai_client.messages.create(
            model      = "claude-opus-4-5",
            max_tokens = 300,
            messages   = [{"role": "user", "content": prompt}]
        )
        raw_text = message.content[0].text.strip()
        data     = json.loads(raw_text)
        return AIAnalysis(
            skills    = data.get("skills", []),
            seniority = data.get("seniority", "Not specified"),
            summary   = data.get("summary", ""),
        )
    except json.JSONDecodeError:
        log.warning(f"AI returned non-JSON for job: {job.title}")
        return AIAnalysis()
    except Exception as e:
        log.error(f"AI analysis failed for '{job.title}': {e}")
        return AIAnalysis()


# ── Main Pipeline ───────────────────────────────────────
def run(max_jobs: int = MAX_JOBS) -> list[Job]:
    """Full pipeline: scrape → parse → AI enrich → return jobs."""
    raw_jobs = fetch_jobs()
    if not raw_jobs:
        log.error("No jobs fetched. Exiting.")
        return []

    jobs: list[Job] = []
    for raw in raw_jobs[:max_jobs]:
        job = parse_job(raw)
        log.info(f"Analysing with AI: {job.title} @ {job.company}")

        analysis         = analyse_with_ai(job)
        job.ai_skills    = analysis.skills
        job.ai_seniority = analysis.seniority
        job.ai_summary   = analysis.summary

        jobs.append(job)
        time.sleep(DELAY)

    log.info(f"Pipeline complete. {len(jobs)} jobs enriched.")
    return jobs


# ── Export ──────────────────────────────────────────────
def save_csv(jobs: list[Job], filename: str = "jobs.csv") -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / filename
    rows = []
    for j in jobs:
        row = asdict(j)
        row["tags"]      = ", ".join(j.tags)
        row["ai_skills"] = ", ".join(j.ai_skills)
        rows.append(row)
    pd.DataFrame(rows).to_csv(path, index=False, encoding="utf-8")
    log.info(f"CSV saved → {path}")


def save_json(jobs: list[Job], filename: str = "jobs.json") -> None:
    OUTPUT_DIR.mkdir(exist_ok=True)
    path = OUTPUT_DIR / filename
    with open(path, "w", encoding="utf-8") as f:
        json.dump([asdict(j) for j in jobs], f, indent=2, ensure_ascii=False)
    log.info(f"JSON saved → {path}")


# ── Entry Point ─────────────────────────────────────────
if __name__ == "__main__":
    jobs = run(max_jobs=MAX_JOBS)
    if jobs:
        save_csv(jobs)
        save_json(jobs)

        df = pd.DataFrame([asdict(j) for j in jobs])
        print("\n── Summary ──────────────────────────────────")
        print(f"Total jobs scraped  : {len(df)}")
        print(f"Companies           : {df['company'].nunique()} unique")
        print(f"Most common seniority: {df['ai_seniority'].mode()[0]}")
        print(f"\nTop 10 most required skills:")
        from collections import Counter
        all_skills = [s for j in jobs for s in j.ai_skills]
        for skill, count in Counter(all_skills).most_common(10):
            print(f"  {skill:<25} {count} jobs")
        print("──────────────────────────────────────────────\n")
