# 💼 Job Listings Scraper + AI Skill Extractor

A professional Python scraper that collects remote job listings and uses **Claude AI** to automatically extract required skills, seniority level, and a one-line summary from each job description.

## ✨ What Makes This Special
This is not just a scraper — it is an **AI-enriched data pipeline.** Raw job descriptions are sent to Claude AI, which returns structured, clean insights automatically.

## 🔍 What It Collects
| Field | Source |
|---|---|
| Job title, company, location | Scraped |
| Salary, tags, date, URL | Scraped |
| Required skills | 🤖 AI extracted |
| Seniority level | 🤖 AI extracted |
| One-line summary | 🤖 AI extracted |

## 📦 Output
- `output/jobs.csv` — full dataset, Excel-ready
- `output/jobs.json` — structured JSON

## 🚀 How to Run

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Set your Anthropic API key
```bash
# On Windows:
set ANTHROPIC_API_KEY=your_key_here

# On Mac/Linux:
export ANTHROPIC_API_KEY=your_key_here
```

Get a free API key at: https://console.anthropic.com

### 3. Run
```bash
python scraper.py
```

## 🛠️ Tech Stack
| Tool | Purpose |
|---|---|
| `requests` | Fetch job data from API |
| `pandas` | Export and analyse data |
| `anthropic` | Claude AI for skill extraction |
| `dataclasses` | Clean, typed data models |
| `logging` | Professional pipeline logging |

## 📁 Project Structure
```
project2_job_scraper_ai/
│
├── scraper.py          ← Full AI-powered pipeline
├── requirements.txt    ← Dependencies
├── output/
│   ├── jobs.csv        ← Generated after running
│   └── jobs.json       ← Generated after running
└── README.md
```

## 💡 Business Use Cases
- **Recruitment agencies** — auto-analyse hundreds of job posts
- **Job seekers** — find which skills are most in demand
- **HR departments** — benchmark job descriptions against market
- **Market researchers** — track hiring trends over time

## 👤 Author
**Your Name** — Python & AI Developer
- GitHub: github.com/yourname
- LinkedIn: linkedin.com/in/yourname
