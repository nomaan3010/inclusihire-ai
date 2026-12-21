from io import BytesIO
from docx import Document
from pypdf import PdfReader
from inclusihire.schemas import AuditResult
from inclusihire.reports import make_docx, make_pdf, make_txt


def sample_result():
    return AuditResult.model_validate({
        "role_title": "People Operations Associate",
        "summary": "The description is clear overall and uses mostly job-relevant language.",
        "clarity_score": 84,
        "clarity_rationale": "The responsibilities are concrete and the required skills are understandable.",
        "flags": [],
        "rewritten_jd": "People Operations Associate\n\nSupport onboarding, employee records and recruitment coordination.",
        "competencies": ["Communication", "Organisation", "Confidentiality", "Collaboration"],
        "interview_questions": [{
            "competency": f"Competency {i}",
            "question": "Tell me about a time you helped a team improve a process.",
            "strong_answer": "A strong answer explains the situation, actions taken and the outcome.",
            "evaluation_indicators": ["Clear context", "Specific actions"],
        } for i in range(4)],
    })


def test_txt_report_contains_key_sections():
    content = make_txt(sample_result()).decode()
    assert "Inclusivity score: 100/100 (Excellent)" in content
    assert "BEHAVIOURAL INTERVIEW QUESTIONS" in content


def test_docx_report_is_readable():
    document = Document(BytesIO(make_docx(sample_result())))
    assert any("InclusiHire AI" in p.text for p in document.paragraphs)


def test_pdf_report_is_readable():
    reader = PdfReader(BytesIO(make_pdf(sample_result())))
    text = " ".join(page.extract_text() or "" for page in reader.pages)
    assert "InclusiHire AI" in text
    assert "Behavioural interview questions" in text
