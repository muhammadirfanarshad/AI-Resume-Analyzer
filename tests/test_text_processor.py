"""
Automated tests for text cleaning and normalization.
"""

import pytest

from modules.text_processor import (
    TextProcessingError,
    clean_text_for_display,
    clean_text_for_matching,
    process_text,
)


def test_empty_text_is_rejected() -> None:
    with pytest.raises(
        TextProcessingError,
        match="empty",
    ):
        process_text("   \n\t   ")


def test_non_string_input_is_rejected() -> None:
    with pytest.raises(
        TextProcessingError,
        match="must be valid text",
    ):
        process_text(123)  # type: ignore[arg-type]


def test_original_text_is_preserved_exactly() -> None:
    raw_text = (
        "Ali Khan\r\n"
        "\r\n"
        "\r\n"
        "  Python\tDeveloper  "
    )

    result = process_text(raw_text)

    assert result.original_text == raw_text


def test_line_endings_spaces_and_blank_lines_are_normalized() -> None:
    raw_text = (
        "Ali Khan\r\n"
        "\r\n"
        "\r\n"
        "  Python\t\tDeveloper  \r"
        "  Git   SQL  "
    )

    display_text = clean_text_for_display(raw_text)

    assert display_text == (
        "Ali Khan\n"
        "\n"
        "Python Developer\n"
        "Git SQL"
    )


def test_zero_width_and_non_breaking_spaces_are_removed() -> None:
    raw_text = (
        "Python\u200bDeveloper\u00a0with\u00a0Git"
    )

    display_text = clean_text_for_display(raw_text)

    assert display_text == "PythonDeveloper with Git"


def test_unicode_quotes_dashes_and_bullets_are_normalized() -> None:
    raw_text = (
        "•  Python\n"
        "● Git\n"
        "“Backend Developer” — Lahore"
    )

    display_text = clean_text_for_display(raw_text)

    assert display_text == (
        '- Python\n'
        '- Git\n'
        '"Backend Developer" - Lahore'
    )


def test_matching_text_is_lowercase_and_simplified() -> None:
    raw_text = (
        "Skills: Python, Django; Git! "
        "Communication & Teamwork."
    )

    matching_text = clean_text_for_matching(raw_text)

    assert matching_text == (
        "skills python django git "
        "communication and teamwork"
    )


def test_matching_text_removes_list_markers() -> None:
    raw_text = (
        "• Python\n"
        "• Git\n"
        "• PostgreSQL"
    )

    matching_text = clean_text_for_matching(raw_text)

    assert matching_text == (
        "python git postgresql"
    )


def test_technical_terms_remain_usable() -> None:
    raw_text = (
        "Skills: C++, C#, Node.js, .NET, "
        "CI/CD, REST-API."
    )

    matching_text = clean_text_for_matching(raw_text)

    assert "c++" in matching_text
    assert "c#" in matching_text
    assert "node.js" in matching_text
    assert ".net" in matching_text
    assert "ci/cd" in matching_text
    assert "rest-api" in matching_text


def test_processing_result_contains_all_text_versions() -> None:
    raw_text = (
        "  Python   Developer\n"
        "Skills: Git, SQL  "
    )

    result = process_text(raw_text)

    assert result.original_text == raw_text

    assert result.display_text == (
        "Python Developer\n"
        "Skills: Git, SQL"
    )

    assert result.matching_text == (
        "python developer skills git sql"
    )


def test_processing_result_metrics_are_available() -> None:
    result = process_text(
        "Python Developer\nGit SQL"
    )

    assert result.original_character_count > 0
    assert result.display_character_count > 0
    assert result.matching_character_count > 0
    assert result.display_word_count == 4
    assert result.matching_word_count == 4
    assert result.display_line_count == 2


def test_display_preview_is_shortened() -> None:
    result = process_text(
        "Python Developer " * 100
    )

    preview = result.create_display_preview(
        max_characters=80
    )

    assert len(preview) < len(result.display_text)
    assert preview.endswith("[Preview shortened]")


def test_matching_preview_is_shortened() -> None:
    result = process_text(
        "Python Developer " * 100
    )

    preview = result.create_matching_preview(
        max_characters=80
    )

    assert len(preview) < len(result.matching_text)
    assert preview.endswith("[Preview shortened]")


def test_zero_length_preview_is_empty() -> None:
    result = process_text(
        "Python Developer"
    )

    assert result.create_display_preview(
        max_characters=0
    ) == ""

    assert result.create_matching_preview(
        max_characters=0
    ) == ""
