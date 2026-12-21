# InclusiHire AI

**Job Description Bias & Culture-Fit Auditor** — an AI-assisted HR-Tech workspace for reviewing job-description language, improving clarity, producing an inclusive rewrite and preparing structured behavioural interview questions.

## What it includes

- Gemini 2.5 Flash analysis through Google's `google-genai` SDK.
- Pydantic-validated structured output and defensive error handling.
- Evidence-led flags for gender-coded language, age-related wording, ableist/exclusionary language, jargon, unnecessary barriers, ambiguity, cultural exclusion and accessibility concerns.
- Deterministic, explainable inclusivity scoring based on distinct findings and severity deductions.
- AI-assessed clarity score with a written rationale.
- Inclusive rewrite that is instructed not to invent employer facts or commitments.
- Exactly four role-relevant behavioural interview questions and strong-answer indicators.
- PDF, DOCX and TXT uploads; PDF, DOCX and TXT audit exports.
- Before/after comparison and sample job descriptions.
- No persistent audit-history database.

## Run locally

1. Install Python 3.10 or newer.
2. Create a virtual environment and activate it.
3. Install dependencies: `pip install -r requirements.txt`.
4. Copy `.env.example` to `.env` and set `GEMINI_API_KEY`.
5. Run `streamlit run app.py`.

Get a Gemini API key from https://aistudio.google.com/apikey. Never commit `.env` or share your key.

## Tests

Run `python -m pytest -q`. Live Gemini calls require a real API key and are not part of the offline test suite.

## Deploy on Streamlit Community Cloud

Choose this repository, branch `main`, and main file `app.py`. Add this to Streamlit Secrets:

```toml
GEMINI_API_KEY = "your_real_key_here"
```

## Privacy and responsible use

The app does not keep a persistent audit-history database. Job-description text is sent to Google Gemini for analysis. Do not submit confidential or personal information unless your organisation has approved that processing. This is a decision-support tool, not legal advice or a scientifically validated fairness metric. A qualified human reviewer must verify findings and job-related requirements.

## Scoring

Inclusivity starts at 100. Distinct findings deduct 3 (Low), 7 (Moderate), 12 (High) or 18 (Critical) points, with duplicates suppressed and the result clamped to 0–100. This is an explainable product heuristic, not a validated fairness measure.
