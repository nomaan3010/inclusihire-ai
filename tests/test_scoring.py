from inclusihire.schemas import BiasFlag
from inclusihire.scoring import calculate_inclusivity_score, score_label


def flag(phrase="young and energetic", category="Age-Related Language", severity="Moderate"):
    return BiasFlag(phrase=phrase, category=category, severity=severity,
                    explanation="This wording may imply a preferred age group.",
                    candidate_impact="Applicants may infer that older candidates are not welcome.",
                    replacement="motivated and collaborative", replacement_rationale="Focuses on observable work behaviours.")


def test_no_flags_scores_one_hundred():
    assert calculate_inclusivity_score([]) == 100


def test_severity_deductions_are_applied():
    assert calculate_inclusivity_score([flag(severity="Low")]) == 97
    assert calculate_inclusivity_score([flag(severity="High")]) == 88
    assert calculate_inclusivity_score([flag(severity="Critical")]) == 82


def test_duplicate_phrase_and_category_count_once():
    assert calculate_inclusivity_score([flag(), flag()]) == 93


def test_distinct_categories_are_counted():
    assert calculate_inclusivity_score([flag(), flag(category="Unnecessary Jargon")]) == 86


def test_score_never_below_zero():
    flags = [flag(phrase=f"phrase {i}", severity="Critical") for i in range(10)]
    assert calculate_inclusivity_score(flags) == 0


def test_score_labels():
    assert score_label(49) == "Needs Work"
    assert score_label(50) == "Good"
    assert score_label(79) == "Good"
    assert score_label(80) == "Excellent"
