"""InclusiHire AI — secure, company-scoped hiring intelligence workspace."""
import csv
import io
import logging
import os
from datetime import datetime

import streamlit as st
from dotenv import load_dotenv

from inclusihire.ai_service import AIServiceError, analyze_job_description
from inclusihire.documents import DocumentError, extract_text
from inclusihire.reports import make_docx, make_pdf, make_txt
from inclusihire.samples import SAMPLES
from inclusihire.scoring import calculate_inclusivity_score, score_label
from inclusihire.schemas import AuditResult
from inclusihire import storage

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
load_dotenv()
st.set_page_config(page_title="InclusiHire AI", page_icon="✳️", layout="wide")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:#F5F7FA;color:#182B3A}
h1,h2,h3{font-family:Manrope,sans-serif;color:#142F4F}
[data-testid="stSidebar"]{background:#102A43}
[data-testid="stSidebar"] *{color:#F2F7FA}
.stButton>button[kind="primary"]{background:#087F82;border-color:#087F82;color:white;border-radius:9px;font-weight:700}
div[data-testid="stMetric"]{background:white;border:1px solid #E2EAF0;border-radius:13px;padding:14px}
.block-container{padding-top:2rem;max-width:1440px}
</style>
""", unsafe_allow_html=True)


def get_key():
    try:
        return str(st.secrets.get("GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY", ""))
    except Exception:
        return os.getenv("GEMINI_API_KEY", "")


def auth_screen():
    st.markdown("## ✳ InclusiHire AI")
    st.caption("INCLUSIVE HIRING INTELLIGENCE")
    st.title("Make every opportunity more inclusive.")
    st.write("A clear, evidence-led workspace for reviewing job descriptions and improving hiring communication.")
    left, right = st.columns([1.05, 1], gap="large")
    with left:
        st.subheader("A more consistent way to review job descriptions")
        st.markdown("- Identify wording that may create avoidable barriers.\n- Improve clarity without inventing employer commitments.\n- Prepare structured, job-related interview questions.\n- Keep reports in your organisation's private workspace.")
        st.info("InclusiHire supports human review. It does not make hiring decisions or certify legal compliance.")
    with right:
        with st.container(border=True):
            mode = st.radio("Welcome", ["Sign in", "Create account"], horizontal=True)
            with st.form("auth_form"):
                email = st.text_input("Work email", autocomplete="email")
                password = st.text_input("Password", type="password", autocomplete="current-password" if mode == "Sign in" else "new-password")
                confirm = st.text_input("Confirm password", type="password") if mode == "Create account" else ""
                submitted = st.form_submit_button("Sign in" if mode == "Sign in" else "Create account", type="primary", use_container_width=True)
            if submitted:
                if not email.strip() or len(password) < 8:
                    st.error("Enter a valid email address and a password with at least 8 characters.")
                elif mode == "Create account" and password != confirm:
                    st.error("The passwords do not match.")
                else:
                    try:
                        if mode == "Sign in":
                            storage.sign_in(email, password)
                            st.rerun()
                        else:
                            response = storage.sign_up(email, password)
                            if response.session:
                                st.success("Account created. You can continue to company setup.")
                                st.rerun()
                            else:
                                st.success("Account created. Check your inbox to confirm your email, then sign in.")
                    except Exception as exc:
                        logger.warning("Authentication request failed: %s", exc)
                        st.error("We couldn't complete that request. Check your details and try again.")
    st.caption("Your organisation's data is separated by company membership and protected by database access policies.")


user = storage.current_user()
if not user:
    auth_screen()
    st.stop()

try:
    companies = storage.list_companies()
except Exception:
    logger.exception("Could not load company memberships")
    st.error("Your workspace could not be loaded. Check the Supabase configuration and try again.")
    st.stop()

if not companies:
    st.title("Set up your company workspace")
    st.write("Create your organisation's private workspace to begin saving audits.")
    with st.form("company_setup"):
        company_name = st.text_input("Company or organisation name", max_chars=160)
        create = st.form_submit_button("Create workspace", type="primary")
    if create:
        if len(company_name.strip()) < 2:
            st.error("Enter an organisation name with at least 2 characters.")
        else:
            try:
                company = storage.create_company(company_name)
                st.session_state.company_id = company["id"]
                st.session_state.company_name = company["name"]
                st.session_state.company_role = "company_admin"
                st.rerun()
            except Exception:
                logger.exception("Company workspace creation failed")
                st.error("The workspace could not be created. Please try again.")
    st.stop()

company_options = []
company_lookup = {}
for membership in companies:
    company = membership.get("companies") or {}
    if company.get("id"):
        label = company.get("name", "Company workspace")
        company_options.append(label)
        company_lookup[label] = (company["id"], membership.get("role", "viewer"))
selected = st.session_state.get("active_company_name")
if selected not in company_lookup and company_options:
    selected = company_options[0]
selected = st.sidebar.selectbox("WORKSPACE", company_options, index=company_options.index(selected) if selected in company_options else 0)
company_id, company_role = company_lookup[selected]
previous_company_id = st.session_state.get("company_id")
if previous_company_id and previous_company_id != company_id:
    st.session_state.pop("audit_result", None)
    st.session_state.pop("audit_source", None)
    st.session_state.pop("jd", None)
st.session_state.company_id = company_id
st.session_state.company_name = selected
st.session_state.company_role = company_role
st.session_state.active_company_name = selected

with st.sidebar:
    st.markdown("## ✳ InclusiHire AI")
    st.caption("INCLUSIVE HIRING INTELLIGENCE")
    st.write(f"**{selected}**")
    st.caption(st.session_state.get("user_email", ""))
    page = st.radio("WORKSPACE", ["Overview", "New audit", "Audit history"], label_visibility="collapsed")
    st.divider()
    st.caption("AI-assisted decision support · Human review required")
    if st.button("Sign out", use_container_width=True):
        storage.sign_out()
        st.rerun()

entered_api_key = st.sidebar.text_input("Gemini API key", type="password", key="gemini_api_key_input", help="Used only for this session. Configure GEMINI_API_KEY in Streamlit Secrets for a persistent setup.")
api_key = entered_api_key.strip() or get_key()
st.sidebar.caption("API key available" if api_key else "API key required to run live audits")
if page == "Overview":
    st.title("Your hiring workspace")
    st.write("A clear view of your job-description reviews and recent activity.")
    try:
        records = storage.list_audits(company_id)
    except Exception:
        records = []
        st.error("Audit history is temporarily unavailable.")
    total = len(records)
    avg_inclusion = round(sum(x["inclusivity_score"] for x in records) / total) if total else 0
    avg_clarity = round(sum(x["clarity_score"] for x in records) / total) if total else 0
    a,b,c = st.columns(3)
    a.metric("Saved audits", total)
    b.metric("Average inclusivity score", f"{avg_inclusion}/100" if total else "—")
    c.metric("Average clarity score", f"{avg_clarity}/100" if total else "—")
    st.subheader("Recent reviews")
    if records:
        for item in records[:6]:
            with st.container(border=True):
                x,y,z = st.columns([2.2,1,1])
                x.markdown(f"**{item['role_title']}**")
                x.caption(datetime.fromisoformat(item["created_at"].replace("Z","+00:00")).strftime("%d %b %Y · %H:%M UTC"))
                y.metric("Inclusivity", item["inclusivity_score"])
                z.metric("Clarity", item["clarity_score"])
    else:
        st.info("No audits have been saved yet. Start with a new job-description audit.")
elif page == "Audit history":
    st.title("Audit history")
    st.write("Saved reviews for this company workspace.")
    records = storage.list_audits(company_id)
    if not records:
        st.info("No saved audits yet.")
    else:
        csv_buffer = io.StringIO()
        writer = csv.DictWriter(csv_buffer, fieldnames=["id", "role_title", "seniority", "inclusivity_score", "clarity_score", "created_at"])
        writer.writeheader()
        writer.writerows([{k: row.get(k) for k in writer.fieldnames} for row in records])
        st.download_button("Export history as CSV for Google Sheets", csv_buffer.getvalue(), file_name="inclusihire-audit-history.csv", mime="text/csv")
        st.caption("This export is designed for manual import into Google Sheets. It contains summary fields, not the original job-description text.")
        search = st.text_input("Search by role title")
        filtered = [r for r in records if search.casefold() in r["role_title"].casefold()]
        for item in filtered:
            result = AuditResult.model_validate(item["result"])
            with st.expander(f"{item['role_title']} · {item['inclusivity_score']}/100 · {item['created_at'][:10]}"):
                st.write(result.summary)
                st.caption(f"Seniority: {item['seniority']} · Clarity: {item['clarity_score']}/100")
                st.download_button("Download PDF", make_pdf(result), file_name=f"{item['role_title']}-audit.pdf", key=f"pdf-{item['id']}")
                st.download_button("Download DOCX", make_docx(result), file_name=f"{item['role_title']}-audit.docx", key=f"docx-{item['id']}")
                st.download_button("Download TXT", make_txt(result), file_name=f"{item['role_title']}-audit.txt", key=f"txt-{item['id']}")
                if company_role == "company_admin" and st.button("Delete saved audit", key=f"del-{item['id']}"):
                    storage.delete_audit(item["id"])
                    st.rerun()
elif page == "New audit":
    st.title("Job description audit")
    st.write("Review language, strengthen clarity and prepare structured interview questions.")
    sample = st.selectbox("Load a sample job description", ["Choose sample…", *SAMPLES.keys()])
    if st.button("Load sample", disabled=sample == "Choose sample…"):
        st.session_state.jd = SAMPLES[sample]
    uploaded = st.file_uploader("Upload a job description", type=["pdf", "docx", "txt"])
    if uploaded:
        try:
            st.session_state.jd = extract_text(uploaded.name, uploaded.getvalue())
            st.success(f"Extracted {len(st.session_state.jd):,} characters.")
        except DocumentError as exc:
            st.error(str(exc))
    jd = st.text_area("Job description", key="jd", height=300, placeholder="Paste the complete job description here…")
    seniority = st.selectbox("Role seniority", ["Entry-Level / Fresher", "Mid-Level", "Senior"])
    if st.button("Audit job description", type="primary", use_container_width=True):
        if len(jd.strip()) < 80:
            st.error("Please provide at least 80 characters of job-description text.")
        elif not api_key:
            st.error("The AI service is not configured. Add GEMINI_API_KEY to app secrets.")
        else:
            with st.spinner("Reviewing the job description…"):
                try:
                    result = analyze_job_description(api_key, jd, seniority)
                    score = calculate_inclusivity_score(result.flags)
                    storage.save_audit(company_id, result.role_title, seniority, jd, result, score)
                    st.session_state.audit_result = result.model_dump(mode="json")
                    st.session_state.audit_source = jd
                    st.success("Audit complete and saved to your company workspace.")
                except AIServiceError as exc:
                    st.error(str(exc))
                except Exception:
                    logger.exception("Audit failed")
                    st.error("The audit could not be completed or saved. Please try again.")

result_data = st.session_state.get("audit_result")
if result_data and page == "New audit":
    result = AuditResult.model_validate(result_data)
    score = calculate_inclusivity_score(result.flags)
    st.divider()
    st.header(f"Audit results — {result.role_title}")
    st.write(result.summary)
    a,b,c = st.columns(3)
    a.metric("Inclusivity score", f"{score}/100", score_label(score))
    b.metric("Clarity score", f"{result.clarity_score}/100")
    c.metric("Evidence-backed findings", len(result.flags))
    findings, rewrite, questions = st.tabs(["Findings", "Inclusive rewrite", "Interview questions"])
    with findings:
        if not result.flags:
            st.success("No evidence-backed bias or exclusion flags were identified in the supplied text.")
        for i, flag in enumerate(result.flags, 1):
            with st.expander(f"{i}. {flag.phrase} — {flag.severity}"):
                st.caption(flag.category)
                st.write("**Why it matters:**", flag.explanation)
                st.write("**Potential candidate impact:**", flag.candidate_impact)
                st.write("**Suggested replacement:**", flag.replacement)
                st.write(flag.replacement_rationale)
        st.subheader(f"Clarity rationale · {result.clarity_score}/100")
        st.write(result.clarity_rationale)
        st.caption("The inclusivity score is an explainable product heuristic, not a validated measure of hiring fairness.")
    with rewrite:
        st.text_area("Inclusive rewritten job description", result.rewritten_jd, height=420)
        st.download_button("Download rewritten JD", result.rewritten_jd, file_name="inclusive-job-description.txt")
        x,y = st.columns(2)
        x.text_area("Original", st.session_state.get("audit_source", ""), height=240)
        y.text_area("Rewritten", result.rewritten_jd, height=240)
    with questions:
        for i, question in enumerate(result.interview_questions, 1):
            with st.expander(f"{i}. {question.competency}", expanded=True):
                st.write(question.question)
                st.write("**Strong answer:**", question.strong_answer)
                st.write("**Evaluation indicators:**", " · ".join(question.evaluation_indicators))
        qtxt = "\n\n".join(f"{i}. {q.competency}\n{q.question}\nStrong answer: {q.strong_answer}\nIndicators: {', '.join(q.evaluation_indicators)}" for i,q in enumerate(result.interview_questions,1))
        st.download_button("Download interview questions", qtxt, file_name="interview-questions.txt")
    st.subheader("Export complete audit")
    d1,d2,d3 = st.columns(3)
    d1.download_button("PDF report", make_pdf(result), file_name="inclusihire-audit.pdf", mime="application/pdf", use_container_width=True)
    d2.download_button("DOCX report", make_docx(result), file_name="inclusihire-audit.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", use_container_width=True)
    d3.download_button("TXT report", make_txt(result), file_name="inclusihire-audit.txt", mime="text/plain", use_container_width=True)

st.divider()
st.caption("InclusiHire AI · AI-assisted guidance only. Findings require human review and must not be used as the sole basis for employment decisions.")
