"""
Automated tests for basic candidate-information extraction.
"""

import pytest

from modules.candidate_extractor import (
    CandidateExtractionError,
    extract_candidate_information,
)


def test_empty_text_is_rejected() -> None:
    with pytest.raises(
        CandidateExtractionError,
        match="empty resume text",
    ):
        extract_candidate_information("   \n   ")


def test_non_string_input_is_rejected() -> None:
    with pytest.raises(
        CandidateExtractionError,
        match="valid text",
    ):
        extract_candidate_information(
            123  # type: ignore[arg-type]
        )


def test_complete_candidate_information_is_extracted() -> None:
    resume_text = """
Ali Khan
Junior Python Developer
Email: Ali.Khan@example.com
Phone: +92 300 1234567
LinkedIn: linkedin.com/in/ali-khan
GitHub: github.com/alikhan
Portfolio: alikhan.dev
"""

    result = extract_candidate_information(
        resume_text
    )

    assert result.name == "Ali Khan"
    assert result.email == "ali.khan@example.com"
    assert result.phone == "+923001234567"
    assert (
        result.linkedin_url
        == "https://linkedin.com/in/ali-khan"
    )
    assert (
        result.github_url
        == "https://github.com/alikhan"
    )
    assert (
        result.portfolio_url
        == "https://alikhan.dev"
    )
    assert result.has_contact_information
    assert result.has_profile_links


def test_missing_optional_information_returns_none() -> None:
    resume_text = """
Sara Ahmed
Junior Developer
Skills
Python
Git
"""

    result = extract_candidate_information(
        resume_text
    )

    assert result.name == "Sara Ahmed"
    assert result.email is None
    assert result.phone is None
    assert result.linkedin_url is None
    assert result.github_url is None
    assert result.portfolio_url is None
    assert not result.has_contact_information
    assert not result.has_profile_links


def test_duplicate_emails_are_removed() -> None:
    resume_text = """
Ali Khan
Email: ALI@EXAMPLE.COM
Alternative Email: ali@example.com
Work Email: ali.khan@company.com
"""

    result = extract_candidate_information(
        resume_text
    )

    assert result.email == "ali@example.com"
    assert result.all_emails == (
        "ali@example.com",
        "ali.khan@company.com",
    )


def test_phone_number_is_normalized() -> None:
    resume_text = """
Ali Khan
Phone: 0300-1234567
"""

    result = extract_candidate_information(
        resume_text
    )

    assert result.phone == "03001234567"


def test_phone_number_with_country_code_is_normalized() -> None:
    resume_text = """
Ali Khan
Phone: +92 (300) 123-4567
"""

    result = extract_candidate_information(
        resume_text
    )

    assert result.phone == "+923001234567"


def test_duplicate_phone_numbers_are_removed() -> None:
    resume_text = """
Ali Khan
Phone: 0300-1234567
Mobile: 03001234567
"""

    result = extract_candidate_information(
        resume_text
    )

    assert result.all_phones == (
        "03001234567",
    )


def test_profile_urls_are_classified_correctly() -> None:
    resume_text = """
Ali Khan
linkedin.com/in/alikhan
github.com/alikhan
alikhan.dev
"""

    result = extract_candidate_information(
        resume_text
    )

    assert (
        result.linkedin_url
        == "https://linkedin.com/in/alikhan"
    )

    assert (
        result.github_url
        == "https://github.com/alikhan"
    )

    assert (
        result.portfolio_url
        == "https://alikhan.dev"
    )


def test_email_domain_is_not_treated_as_portfolio_url() -> None:
    resume_text = """
Ali Khan
Email: ali@example.com
"""

    result = extract_candidate_information(
        resume_text
    )

    assert result.email == "ali@example.com"
    assert result.portfolio_url is None


def test_linkedin_and_github_are_not_used_as_portfolio_url() -> None:
    resume_text = """
Ali Khan
linkedin.com/in/alikhan
github.com/alikhan
"""

    result = extract_candidate_information(
        resume_text
    )

    assert result.linkedin_url is not None
    assert result.github_url is not None
    assert result.portfolio_url is None


def test_heading_is_not_used_as_candidate_name() -> None:
    resume_text = """
Resume
Profile
Ali Khan
Junior Python Developer
"""

    result = extract_candidate_information(
        resume_text
    )

    assert result.name == "Ali Khan"


def test_job_title_is_not_used_as_candidate_name() -> None:
    resume_text = """
Software Engineer
Email: ali@example.com
Phone: 03001234567
"""

    result = extract_candidate_information(
        resume_text
    )

    assert result.name is None


def test_name_can_be_found_after_contact_line() -> None:
    resume_text = """
Email: ali@example.com
Ali Khan
Junior Python Developer
"""

    result = extract_candidate_information(
        resume_text
    )

    assert result.name == "Ali Khan"


def test_first_unique_email_and_phone_are_primary() -> None:
    resume_text = """
Ali Khan
Email: personal@example.com
Email: work@example.com
Phone: 03001234567
Phone: +923111234567
"""

    result = extract_candidate_information(
        resume_text
    )

    assert result.email == "personal@example.com"
    assert result.phone == "03001234567"

    assert result.all_emails == (
        "personal@example.com",
        "work@example.com",
    )

    assert result.all_phones == (
        "03001234567",
        "+923111234567",
    )


def test_display_value_returns_fallback_for_missing_data() -> None:
    result = extract_candidate_information(
        "Ali Khan"
    )

    assert (
        result.display_value(None)
        == "Not detected"
    )

    assert (
        result.display_value("Ali Khan")
        == "Ali Khan"
    )
