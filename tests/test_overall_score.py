"""
Automated tests for Overall Match Score calculation.
"""

import pytest

from config import OVERALL_SCORE_WEIGHTS, validate_overall_score_weights
from modules.score_calculator import (
    OVERALL_MATCH_UNAVAILABLE_WARNING,
    ScoreCalculationError,
    calculate_overall_match_score,
)


def test_correct_weighted_calculation() -> None:
    result = calculate_overall_match_score(
        skills_match_score=70,
        semantic_similarity_score=80,
        ats_compatibility_score=85,
        resume_completeness_score=90,
    )

    assert result.score == 78.0


def test_all_scores_at_one_hundred_return_one_hundred() -> None:
    result = calculate_overall_match_score(
        skills_match_score=100,
        semantic_similarity_score=100,
        ats_compatibility_score=100,
        resume_completeness_score=100,
    )

    assert result.score == 100.0


def test_all_scores_at_zero_return_zero() -> None:
    result = calculate_overall_match_score(
        skills_match_score=0,
        semantic_similarity_score=0,
        ats_compatibility_score=0,
        resume_completeness_score=0,
    )

    assert result.score == 0.0


def test_decimal_values_round_correctly() -> None:
    result = calculate_overall_match_score(
        skills_match_score=33.33,
        semantic_similarity_score=66.66,
        ats_compatibility_score=50,
        resume_completeness_score=75,
    )

    assert result.score == 50.83


def test_missing_skills_score_returns_none_overall_score() -> None:
    result = calculate_overall_match_score(
        skills_match_score=None,
        semantic_similarity_score=80,
        ats_compatibility_score=85,
        resume_completeness_score=90,
    )

    assert result.score is None
    assert result.skills_match_score is None
    assert result.warning == OVERALL_MATCH_UNAVAILABLE_WARNING
    assert not result.can_display_score


def test_negative_score_is_rejected() -> None:
    with pytest.raises(
        ScoreCalculationError,
        match="Skills Match Score must be between 0 and 100",
    ):
        calculate_overall_match_score(
            skills_match_score=-1,
            semantic_similarity_score=80,
            ats_compatibility_score=85,
            resume_completeness_score=90,
        )


def test_score_above_one_hundred_is_rejected() -> None:
    with pytest.raises(
        ScoreCalculationError,
        match="AI Semantic Similarity Score must be between 0 and 100",
    ):
        calculate_overall_match_score(
            skills_match_score=70,
            semantic_similarity_score=101,
            ats_compatibility_score=85,
            resume_completeness_score=90,
        )


def test_overall_score_weights_total_one() -> None:
    validate_overall_score_weights(OVERALL_SCORE_WEIGHTS)

    assert OVERALL_SCORE_WEIGHTS == {
        "skills_match": 0.40,
        "semantic_similarity": 0.30,
        "ats_compatibility": 0.20,
        "resume_completeness": 0.10,
    }


def test_can_display_score_property() -> None:
    valid_result = calculate_overall_match_score(
        skills_match_score=70,
        semantic_similarity_score=80,
        ats_compatibility_score=85,
        resume_completeness_score=90,
    )
    invalid_result = calculate_overall_match_score(
        skills_match_score=None,
        semantic_similarity_score=80,
        ats_compatibility_score=85,
        resume_completeness_score=90,
    )

    assert valid_result.can_display_score
    assert not invalid_result.can_display_score
