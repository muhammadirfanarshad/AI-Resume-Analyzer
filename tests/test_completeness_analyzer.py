"""
Automated tests for Resume Completeness Score calculation.
"""

from modules.completeness_analyzer import (
    COMPLETENESS_WEIGHTS,
    calculate_resume_completeness,
)
from modules.section_detector import (
    SECTION_LABELS,
    SECTION_ORDER,
    ResumeSectionAnalysis,
)


def _build_section_analysis(
    available_section_keys: tuple[str, ...],
) -> ResumeSectionAnalysis:
    available_sections = tuple(
        SECTION_LABELS[section_key]
        for section_key in SECTION_ORDER
        if section_key in available_section_keys
    )

    missing_sections = tuple(
        SECTION_LABELS[section_key]
        for section_key in SECTION_ORDER
        if section_key not in available_section_keys
    )

    detected_headings = {
        section_key: SECTION_LABELS[section_key]
        for section_key in available_section_keys
        if section_key != "contact_information"
    }

    return ResumeSectionAnalysis(
        available_sections=available_sections,
        missing_sections=missing_sections,
        detected_headings=detected_headings,
        standard_heading_count=len(detected_headings),
        total_expected_sections=len(SECTION_ORDER),
    )


def test_all_sections_returns_one_hundred() -> None:
    result = calculate_resume_completeness(
        _build_section_analysis(SECTION_ORDER)
    )

    assert result.score == 100
    assert result.missing_sections == ()
    assert all(check.available for check in result.checks)


def test_no_sections_returns_zero() -> None:
    result = calculate_resume_completeness(
        _build_section_analysis(())
    )

    assert result.score == 0
    assert result.available_sections == ()
    assert all(not check.available for check in result.checks)


def test_contact_skills_and_education_only() -> None:
    result = calculate_resume_completeness(
        _build_section_analysis(
            (
                "contact_information",
                "skills",
                "education",
            )
        )
    )

    assert result.score == 50
    assert result.available_sections == (
        "Contact Information",
        "Skills",
        "Education",
    )


def test_missing_certifications_subtracts_only_five() -> None:
    result = calculate_resume_completeness(
        _build_section_analysis(
            tuple(
                section_key
                for section_key in SECTION_ORDER
                if section_key != "certifications"
            )
        )
    )

    assert result.score == 95

    certifications_check = next(
        check
        for check in result.checks
        if check.section_key == "certifications"
    )

    assert not certifications_check.available
    assert certifications_check.earned_points == 0
    assert certifications_check.maximum_points == 5


def test_missing_projects_subtracts_fifteen() -> None:
    result = calculate_resume_completeness(
        _build_section_analysis(
            tuple(
                section_key
                for section_key in SECTION_ORDER
                if section_key != "projects"
            )
        )
    )

    assert result.score == 85

    projects_check = next(
        check
        for check in result.checks
        if check.section_key == "projects"
    )

    assert not projects_check.available
    assert projects_check.earned_points == 0
    assert projects_check.maximum_points == 15


def test_every_check_reports_correct_points() -> None:
    result = calculate_resume_completeness(
        _build_section_analysis(
            (
                "contact_information",
                "skills",
            )
        )
    )

    for check in result.checks:
        expected_points = (
            COMPLETENESS_WEIGHTS[check.section_key]
            if check.available
            else 0
        )

        assert check.earned_points == expected_points
        assert (
            check.maximum_points
            == COMPLETENESS_WEIGHTS[check.section_key]
        )


def test_score_remains_integer_in_valid_range() -> None:
    result = calculate_resume_completeness(
        _build_section_analysis(
            (
                "contact_information",
                "professional_summary",
                "education",
            )
        )
    )

    assert isinstance(result.score, int)
    assert 0 <= result.score <= 100
