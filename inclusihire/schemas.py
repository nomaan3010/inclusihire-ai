"""Validated data contracts for InclusiHire AI."""
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field, field_validator

BiasCategory = Literal[
    "Gender-Coded Language", "Age-Related Language", "Ableist or Exclusionary Language",
    "Unnecessary Jargon", "Unrealistic or Unnecessary Barrier", "Ambiguous Requirement",
    "Cultural Exclusion", "Accessibility Concern", "Other Job-Relevance Concern"
]
Severity = Literal["Low", "Moderate", "High", "Critical"]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class BiasFlag(StrictModel):
    phrase: str = Field(min_length=2, max_length=500, description="Exact phrase copied from the supplied job description.")
    category: BiasCategory
    severity: Severity
    explanation: str = Field(min_length=12, max_length=1200)
    candidate_impact: str = Field(min_length=12, max_length=1000)
    replacement: str = Field(min_length=2, max_length=500)
    replacement_rationale: str = Field(min_length=8, max_length=700)

    @field_validator("phrase")
    @classmethod
    def phrase_must_be_specific(cls, value: str) -> str:
        if len(value.strip()) < 2:
            raise ValueError("A flagged phrase must quote specific source text.")
        return value


class InterviewQuestion(StrictModel):
    competency: str = Field(min_length=2, max_length=120)
    question: str = Field(min_length=12, max_length=700)
    strong_answer: str = Field(min_length=12, max_length=1000)
    evaluation_indicators: list[str] = Field(min_length=2, max_length=6)


class AuditResult(StrictModel):
    role_title: str = Field(min_length=2, max_length=180)
    summary: str = Field(min_length=20, max_length=1800)
    clarity_score: int = Field(ge=0, le=100)
    clarity_rationale: str = Field(min_length=15, max_length=900)
    flags: list[BiasFlag] = Field(max_length=40)
    rewritten_jd: str = Field(min_length=80, max_length=16000)
    competencies: list[str] = Field(min_length=4, max_length=8)
    interview_questions: list[InterviewQuestion] = Field(min_length=4, max_length=4)
