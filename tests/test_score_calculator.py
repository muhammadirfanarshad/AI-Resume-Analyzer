"""
Automated tests for Skills Match Score calculation.
"""

from modules.skills_extractor import ExtractedSkills
from modules.score_calculator import (
    NO_JOB_REQUIREMENTS_WARNING,
    calculate_skills_match,
)


def _extracted_skills(
    skill_names: tuple[str, ...],
) -> ExtractedSkills:
    return ExtractedSkills(
        skill_names=skill_names,
        skills_by_category={},
    )


def test_exact_full_match_returns_one_hundred() -> None:
    resume = _extracted_skills(
        ("python", "git", "docker")
    )
    job = _extracted_skills(
        ("python", "git", "docker")
    )

    result = calculate_skills_match(resume, job)

    assert result.skills_match_score == 100.0
    assert result.matched_skills == (
        "python",
        "git",
        "docker",
    )
    assert result.missing_skills == ()
    assert result.warning is None


def test_partial_match_returns_expected_score() -> None:
    resume = _extracted_skills(
        ("python", "git", "postgresql")
    )
    job = _extracted_skills(
        ("python", "git", "docker", "aws")
    )

    result = calculate_skills_match(resume, job)

    assert result.skills_match_score == 50.0
    assert result.matched_skills == ("python", "git")
    assert result.missing_skills == ("docker", "aws")


def test_no_match_returns_zero() -> None:
    resume = _extracted_skills(("python", "flask"))
    job = _extracted_skills(("java", "spring boot"))

    result = calculate_skills_match(resume, job)

    assert result.skills_match_score == 0.0
    assert result.matched_skills == ()
    assert result.missing_skills == (
        "java",
        "spring boot",
    )


def test_extra_resume_skills_do_not_increase_score() -> None:
    resume = _extracted_skills(
        ("python", "git", "docker", "aws", "kubernetes")
    )
    job = _extracted_skills(
        ("python", "git")
    )

    result = calculate_skills_match(resume, job)

    assert result.skills_match_score == 100.0
    assert result.matched_count == 2
    assert result.required_count == 2


def test_job_requirement_order_is_preserved() -> None:
    resume = _extracted_skills(
        ("aws", "python", "docker")
    )
    job = _extracted_skills(
        ("docker", "python", "aws")
    )

    result = calculate_skills_match(resume, job)

    assert result.matched_skills == (
        "docker",
        "python",
        "aws",
    )
    assert result.missing_skills == ()


def test_no_job_requirements_returns_none_score_and_warning() -> None:
    resume = _extracted_skills(("python", "git"))
    job = _extracted_skills(())

    result = calculate_skills_match(resume, job)

    assert result.skills_match_score is None
    assert result.warning == NO_JOB_REQUIREMENTS_WARNING
    assert result.required_count == 0


def test_duplicate_extracted_skills_are_handled_safely() -> None:
    resume = ExtractedSkills(
        skill_names=("python", "python", "git"),
        skills_by_category={},
    )
    job = _extracted_skills(
        ("python", "git")
    )

    result = calculate_skills_match(resume, job)

    assert result.skills_match_score == 100.0
    assert result.matched_count == 2


def test_empty_resume_skills_with_valid_requirements_returns_zero() -> None:
    resume = _extracted_skills(())
    job = _extracted_skills(
        ("python", "docker")
    )

    result = calculate_skills_match(resume, job)

    assert result.skills_match_score == 0.0
    assert result.matched_count == 0
    assert result.missing_count == 2
    assert result.required_count == 2


def test_counts_are_correct() -> None:
    resume = _extracted_skills(
        ("python", "git", "postgresql")
    )
    job = _extracted_skills(
        ("python", "git", "docker", "aws")
    )

    result = calculate_skills_match(resume, job)

    assert result.required_count == 4
    assert result.matched_count == 2
    assert result.missing_count == 2
