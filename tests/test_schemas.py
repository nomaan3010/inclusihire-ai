import pytest
from pydantic import ValidationError
from inclusihire.schemas import AuditResult


def valid_payload():
    return {
        "role_title": "People Operations Associate",
        "summary": "The job description is generally clear and includes relevant responsibilities.",
        "clarity_score": 82,
        "clarity_rationale": "Responsibilities are concrete, though some requirements could be more specific.",
        "flags": [],
        "rewritten_jd": "People Operations Associate\n\nSupport onboarding, employee records and recruitment coordination with care and accuracy.",
        "competencies": ["Communication", "Organisation", "Confidentiality", "Collaboration"],
        "interview_questions": [
            {"competency": f"Competency {i}", "question": "Tell me about a time you improved a process for a team.",
             "strong_answer": "A strong answer explains the context, the candidate's actions and the measurable result.",
             "evaluation_indicators": ["Clear context", "Specific actions"]}
            for i in range(4)
        ],
    }


def test_valid_result_parses():
    result = AuditResult.model_validate(valid_payload())
    assert len(result.interview_questions) == 4


def test_rejects_wrong_question_count():
    payload = valid_payload()
    payload["interview_questions"] = payload["interview_questions"][:3]
    with pytest.raises(ValidationError):
        AuditResult.model_validate(payload)


def test_rejects_extra_fields():
    payload = valid_payload()
    payload["untrusted_extra"] = "not allowed"
    with pytest.raises(ValidationError):
        AuditResult.model_validate(payload)


def test_rejects_out_of_range_clarity():
    payload = valid_payload()
    payload["clarity_score"] = 120
    with pytest.raises(ValidationError):
        AuditResult.model_validate(payload)
