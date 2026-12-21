"""InclusiHire AI — job description inclusion auditor."""
import logging
import os

import streamlit as st
from dotenv import load_dotenv

from inclusihire.ai_service import AIServiceError, analyze_job_description
from inclusihire.documents import DocumentError, extract_text
from inclusihire.reports import make_docx, make_pdf, make_txt
from inclusihire.samples import SAMPLES
from inclusihire.scoring import calculate_inclusivity_score, score_label

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

load_dotenv()
st.set_page_config(page_title="InclusiHire AI", page_icon="✳️", layout="wide")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:#F5F8FB}
h1,h2,h3{font-family:Manrope,sans-serif;color:#142F4F}
[data-testid="stSidebar"]{background:#102A43}
[data-testid="stSidebar"] *{color:#F2F7FA}
.stButton>button[kind="primary"]{background:#087F82;border-color:#087F82;color:white;border-radius:9px;font-weight:700}
.metric{background:white;border:1px solid #E2EAF0;border-radius:14px;padding:16px}
</style>
""", unsafe_allow_html=True)


def get_key():
    try:
        return str(st.secrets.get("GEMINI_API_KEY", "") or os.getenv("GEMINI_API_KEY", ""))
    except Exception:
        return os.getenv("GEMINI_API_KEY", "")


with st.sidebar:
    st.markdown("## ✳ InclusiHire AI")
    st.caption("INCLUSIVE HIRING INTELLIGENCE")
    entered = st.text_input(
        "Gemini API key",
        type="password",
        help="Session-only. Or configure GEMINI_API_KEY in Streamlit Secrets.",
    )
    api_key = entered.strip() or get_key()
    st.caption("API key available" if api_key else "API key required for live audits")
    st.divider()
    sample = st.selectbox("Load a sample JD", ["Choose sample…", *SAMPLES.keys()])
    if st.button("Load sample", disabled=sample == "Choose sample…"):
        st.session_state.jd = SAMPLES[sample]
    st.divider()
    st.caption("No persistent audit history is stored. Job-description text is sent to Google Gemini for analysis.")

st.title("Make every opportunity more inclusive.")
st.write("Audit job descriptions for avoidable barriers, improve clarity and create structured, job-relevant interview questions.")
left, right = st.columns([1.6, 1])
with left:
    uploaded = st.file_uploader("Upload a job description (PDF, DOCX or TXT)", type=["pdf", "docx", "txt"])
    if uploaded:
        try:
            extracted = extract_text(uploaded.name, uploaded.getvalue())
            st.session_state.jd = extracted
            st.success(f"Extracted {len(extracted):,} characters")
        except DocumentError as exc:
            st.error(str(exc))
    jd = st.text_area("Job description", key="jd", height=330, placeholder="Paste the complete job description here…")
    seniority = st.selectbox("Role seniority", ["Entry-Level / Fresher", "Mid-Level", "Senior"])
    run = st.button("Audit Job Description", type="primary", use_container_width=True)
with right:
    st.subheader("What the audit checks")
    st.markdown("- Gender-coded and age-related wording\n- Ableist or exclusionary language\n- Unnecessary credentials and barriers\n- Jargon, ambiguity and accessibility\n- Four behavioural interview questions")
    st.info("Scores are explainable indicators, not validated measures of hiring fairness or legal determinations. Human review is essential.")

if run:
    if len(jd.strip()) < 80:
        st.error("Please provide at least 80 characters of job-description text.")
    elif not api_key:
        st.error("Add a Gemini API key in the sidebar or configure GEMINI_API_KEY in Streamlit Secrets.")
    else:
        with st.spinner("Analysing the job description…"):
            try:
                st.session_state.audit = analyze_job_description(api_key, jd, seniority)
                st.session_state.audit_source = jd
            except AIServiceError as exc:
                st.error(str(exc))
            except Exception:
                logger.exception("Unexpected error during job-description audit")
                st.error("The audit could not be completed because of an unexpected app error. Please try again.")

result = st.session_state.get("audit")
if result:
    score = calculate_inclusivity_score(result.flags)
    st.divider()
    st.header(f"Audit results — {result.role_title}")
    st.write(result.summary)
    a, b, c = st.columns(3)
    a.metric("Inclusivity score", f"{score}/100", score_label(score))
    b.metric("Clarity score", f"{result.clarity_score}/100")
    c.metric("Evidence-backed flags", len(result.flags))
    tabs = st.tabs(["Findings", "Inclusive rewrite", "Interview questions"])
    with tabs[0]:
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
        st.caption("Inclusivity score starts at 100 and deducts 3/7/12/18 points for distinct Low/Moderate/High/Critical findings. This is a product heuristic, not a validated fairness metric.")
    with tabs[1]:
        st.text_area("Inclusive rewritten job description", result.rewritten_jd, height=420)
        st.download_button("Download rewritten JD", result.rewritten_jd, file_name="inclusive-job-description.txt")
        x, y = st.columns(2)
        x.text_area("Original", st.session_state.get("audit_source", ""), height=240)
        y.text_area("Rewritten", result.rewritten_jd, height=240)
    with tabs[2]:
        for i, question in enumerate(result.interview_questions, 1):
            with st.expander(f"{i}. {question.competency}", expanded=True):
                st.write(question.question)
                st.write("**Strong answer:**", question.strong_answer)
                st.write("**Evaluation indicators:**", " · ".join(question.evaluation_indicators))
        qtxt = "\n\n".join(
            f"{i}. {question.competency}\n{question.question}\nStrong answer: {question.strong_answer}\nIndicators: {', '.join(question.evaluation_indicators)}"
            for i, question in enumerate(result.interview_questions, 1)
        )
        st.download_button("Download interview questions", qtxt, file_name="interview-questions.txt")
    st.subheader("Export complete audit")
    d1, d2, d3 = st.columns(3)
    d1.download_button("PDF report", make_pdf(result), file_name="inclusihire-audit.pdf", mime="application/pdf", use_container_width=True)
    d2.download_button("DOCX report", make_docx(result), file_name="inclusihire-audit.docx", mime="application/vnd.openxmlformats-officedocument.wordprocessingml.document", use_container_width=True)
    d3.download_button("TXT report", make_txt(result), file_name="inclusihire-audit.txt", mime="text/plain", use_container_width=True)

st.divider()
st.caption("InclusiHire AI · AI-assisted guidance only. Findings require human review and must not be used as the sole basis for employment decisions.")
