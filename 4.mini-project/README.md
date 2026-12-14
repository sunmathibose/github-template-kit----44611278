# AI-54: Online Course Recommender

## Problem & Dataset Source
Recommends an ordered learning path from `course_catalogue.csv` (105 synthetic rows included in `data/course_catalogue.csv`) based on a learner's goal, skill level, and available time.

## Tech Stack & AI Workflow
- **Frontend & Data:** Streamlit (`app.py`), `pandas` (all filtering, counts, hours totals, schedule allocation, and Python prerequisite/time validation).
- **LLM:** Groq API (`llama-3.3-70b-versatile` default; configurable) for extracting profile JSON, ordering `course_ids`, and explaining course selection.
- **Prompts:** Stored in `prompts/prompt1_project_mentor.txt` and `prompts/prompt2_system_design_mentor.txt`.

## Setup & Run Locally
```bash
pip install -r requirements.txt
cp .env.example .env
# Add your GROQ_API_KEY to .env
streamlit run app.py
```

## Responsible AI Checks
- No invented courses or certificates; recommendations come from the uploaded catalogue.
- Learning paths are suggestions only and do not guarantee a job.
- Do not upload real personal or confidential data. Never commit `.env` or API keys.

## Live Deployment & Test Results
- **Live App Link:** `[Add Streamlit Community Cloud URL after deployment]`
- **Test Results:** See `test-log.md`.
