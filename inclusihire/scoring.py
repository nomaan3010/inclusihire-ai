"""Transparent, deterministic scoring helpers."""
from .schemas import BiasFlag

SEVERITY_DEDUCTIONS = {"Low": 3, "Moderate": 7, "High": 12, "Critical": 18}


def calculate_inclusivity_score(flags: list[BiasFlag]) -> int:
    """Start at 100 and deduct for distinct evidence-backed findings.

    Duplicate findings quoting the same normalized phrase and category are counted once.
    The score is an indicator, not a validated measure of hiring fairness.
    """
    seen: set[tuple[str, str]] = set()
    deductions = 0
    for flag in flags:
        key = (" ".join(flag.phrase.casefold().split()), flag.category)
        if key in seen:
            continue
        seen.add(key)
        deductions += SEVERITY_DEDUCTIONS[flag.severity]
    return max(0, min(100, 100 - deductions))


def score_label(score: int) -> str:
    if score < 50:
        return "Needs Work"
    if score < 80:
        return "Good"
    return "Excellent"


def score_color(score: int) -> str:
    if score < 50:
        return "#D97757"
    if score < 80:
        return "#D5A23C"
    return "#16866B"
