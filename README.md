# InclusiHire AI

An AI-assisted job-description review workspace for HR teams. It identifies potentially exclusionary wording, explains evidence-backed findings, improves clarity, drafts an inclusive rewrite and prepares structured interview questions.

## Current capabilities

- Gemini-powered job-description analysis with validated structured output.
- PDF, DOCX and TXT upload and report exports.
- Findings with quoted source phrases, severity, rationale and suggested alternatives.
- Inclusive rewrite and four structured behavioural interview questions.
- Supabase authentication and company workspaces.
- Tenant-scoped audit history with database-enforced row-level security.
- Company overview with audit counts and average scores.

## Run locally

1. Use Python 3.11.
2. Install dependencies: `pip install -r requirements.txt`.
3. Configure `GEMINI_API_KEY` in environment variables or Streamlit Secrets. The new InclusiHire Supabase URL and publishable key are configured as public application settings; they can be overridden with environment variables if needed.
4. Run `streamlit run app.py`.

Never put a Supabase service-role key in this app. The client uses a publishable key and authenticated user sessions; row-level security controls company data access.

## Streamlit Community Cloud

Choose repository `nomaan3010/inclusihire-ai`, branch `platform-foundation`, and main file `app.py`. Add the existing `GEMINI_API_KEY` in the app's Secrets settings. The app is preconfigured to use its separate InclusiHire Supabase project with a publishable key; no service-role key is used.

Configure Supabase Auth's Site URL and redirect URLs to the final Streamlit app URL before enabling email confirmation for production. Test sign-up, email confirmation, sign-in and sign-out after deployment.

## Database

The tenant schema and applied database migrations are recorded under `supabase/migrations/` using the exact migration versions already applied to the separate InclusiHire project. They create companies, memberships and audit reports, enable row-level security, and scope audit access to company membership. The database is a separate project from Star Vision Fiber Optics.

## Privacy and responsible use

Job-description source text and AI results are stored in the organisation's Supabase workspace so authorised team members can review previous audits. Job-description text is also sent to Google Gemini for analysis. Do not submit confidential candidate or employee data unless your organisation has approved that processing. Apply an appropriate retention policy before production use.

Scores are explainable product indicators, not validated measures of fairness, legal determinations or hiring recommendations. A qualified human reviewer must verify findings and job requirements. The product must never be used as the sole basis for an employment decision.

## Tests

Run `python -m pytest -q`. Automated tests cover document extraction, schemas, scoring and report generation. Live authentication and Gemini calls require configured credentials and are verified separately.
