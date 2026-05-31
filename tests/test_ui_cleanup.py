"""
Automated tests for Module 27 UI cleanup helpers.
"""

from modules.report_view_model import (
    SCORE_NOT_CALCULATED,
    format_dashboard_score,
    score_to_progress_fraction,
)


def test_dashboard_score_formats_percentages() -> None:
    assert format_dashboard_score(78.456) == "78.46%"
    assert format_dashboard_score(85, decimals=0) == "85%"


def test_dashboard_score_handles_missing_values() -> None:
    assert format_dashboard_score(None) == SCORE_NOT_CALCULATED


def test_progress_fraction_clamps_to_valid_range() -> None:
    assert score_to_progress_fraction(None) == 0.0
    assert score_to_progress_fraction(0) == 0.0
    assert score_to_progress_fraction(100) == 1.0
    assert score_to_progress_fraction(150) == 1.0
    assert score_to_progress_fraction(-5) == 0.0
