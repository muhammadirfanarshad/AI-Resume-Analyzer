"""
Automated tests for resume-section detection.
"""

import pytest

from modules.candidate_extractor import (
    CandidateInformation,
    extract_candidate_information,
)
from modules.section_detector import (
    SectionDetectionError,
    detect_resume_sections,
)


def _empty_candidate() -> CandidateInformation:
    return CandidateInformation(
        name=None,
        email=None,
        phone=None,
        linkedin_url=None,
        github_url=None,
        portfolio_url=None,
        all_emails=(),
        all_phones=(),
        all_urls=(),
    )


def _candidate_with_contact() -> CandidateInformation:
    return extract_candidate_information(
        """
Ali Khan
ali@example.com
+92 300 1234567
"""
    )


def test_empty_text_is_rejected() -> None:
    with pytest.raises(
        SectionDetectionError,
        match="empty resume text",
    ):
        detect_resume_sections(
            "   \n   ",
            _empty_candidate(),
        )


def test_non_string_input_is_rejected() -> None:
    with pytest.raises(
        SectionDetectionError,
        match="valid text",
    ):
        detect_resume_sections(
            123,  # type: ignore[arg-type]
            _empty_candidate(),
        )


def test_standard_headings_are_detected() -> None:
    resume_text = """
Ali Khan
ali@example.com
Professional Summary
Skills
Education
Work Experience
Projects
Certifications
"""

    result = detect_resume_sections(
        resume_text,
        _candidate_with_contact(),
    )

    assert result.available_section_count == 7
    assert result.missing_section_count == 0
    assert result.has_section("skills")
    assert result.has_section("education")
    assert result.has_section("work_experience")
    assert result.has_section("projects")
    assert result.has_section("certifications")
    assert result.has_section("professional_summary")
    assert result.has_section("contact_information")


def test_alternative_headings_are_detected() -> None:
    resume_text = """
Ali Khan
ali@example.com
Profile
Technical Skills
Academic Background
Employment History
Academic Projects
Certificates
"""

    result = detect_resume_sections(
        resume_text,
        _candidate_with_contact(),
    )

    assert result.has_section("professional_summary")
    assert result.has_section("skills")
    assert result.has_section("education")
    assert result.has_section("work_experience")
    assert result.has_section("projects")
    assert result.has_section("certifications")
    assert "Profile" in result.detected_headings.values()
    assert (
        "Employment History"
        in result.detected_headings.values()
    )
    assert (
        "Academic Projects"
        in result.detected_headings.values()
    )


def test_heading_with_trailing_colon_is_detected() -> None:
    resume_text = """
Ali Khan
ali@example.com
Skills:
Python, Git, SQL
Education:
Bachelor of Information Technology
"""

    result = detect_resume_sections(
        resume_text,
        _candidate_with_contact(),
    )

    assert result.has_section("skills")
    assert result.has_section("education")
    assert result.detected_headings["skills"] == "Skills"


def test_contact_section_uses_candidate_information() -> None:
    resume_text = """
Ali Khan
Skills
Education
"""

    result = detect_resume_sections(
        resume_text,
        _candidate_with_contact(),
    )

    assert result.has_section("contact_information")


def test_missing_contact_information_is_reported() -> None:
    resume_text = """
Sara Ahmed
Skills
Education
"""

    result = detect_resume_sections(
        resume_text,
        _empty_candidate(),
    )

    assert not result.has_section("contact_information")
    assert "Contact Information" in result.missing_sections


def test_normal_sentence_does_not_match_experience_heading() -> None:
    resume_text = """
Ali Khan
ali@example.com
I have more than three years of experience in Python development.
Skills
Education
"""

    result = detect_resume_sections(
        resume_text,
        _candidate_with_contact(),
    )

    assert not result.has_section("work_experience")
    assert "work_experience" not in result.detected_headings


def test_sample_resume_missing_certifications_only() -> None:
    resume_text = """
Ali Khan
ali@example.com
Professional Summary
Skills
Education
Work Experience
Projects
"""

    result = detect_resume_sections(
        resume_text,
        _candidate_with_contact(),
    )

    assert result.available_section_count == 6
    assert result.missing_section_count == 1
    assert result.has_section("contact_information")
    assert result.has_section("professional_summary")
    assert result.has_section("skills")
    assert result.has_section("education")
    assert result.has_section("work_experience")
    assert result.has_section("projects")
    assert not result.has_section("certifications")
    assert "Certifications" in result.missing_sections


def test_available_and_missing_section_counts_are_correct() -> None:
    resume_text = """
Ali Khan
Skills
Education
"""

    result = detect_resume_sections(
        resume_text,
        _empty_candidate(),
    )

    assert result.available_section_count == 2
    assert result.missing_section_count == 5
    assert result.total_expected_sections == 7


def test_has_section_returns_false_for_unknown_key() -> None:
    resume_text = """
Ali Khan
Skills
"""

    result = detect_resume_sections(
        resume_text,
        _empty_candidate(),
    )

    assert not result.has_section("unknown_section")


def test_uses_standard_headings_when_standard_aliases_are_used() -> None:
    resume_text = """
Ali Khan
Professional Summary
Skills
Education
Work Experience
Projects
"""

    result = detect_resume_sections(
        resume_text,
        _empty_candidate(),
    )

    assert result.standard_heading_count >= 4
    assert result.uses_standard_headings


def test_uses_standard_headings_is_false_for_mostly_alias_headings() -> None:
    resume_text = """
Ali Khan
Profile
Core Competencies
Academic Background
Employment History
Personal Projects
"""

    result = detect_resume_sections(
        resume_text,
        _empty_candidate(),
    )

    assert result.standard_heading_count < 4
    assert not result.uses_standard_headings
