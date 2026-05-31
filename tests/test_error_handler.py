"""
Automated tests for central application error handling.
"""

from unittest.mock import patch

from modules.candidate_extractor import CandidateExtractionError
from modules.database import DatabaseError
from modules.error_handler import (
    ANALYSIS_ERRORS,
    APPLICATION_ERRORS,
    ErrorCategory,
    UNEXPECTED_ERROR_MESSAGE,
    classify_error,
    display_app_error,
    display_app_warning,
    display_missing_report_error,
    display_unavailable_page_error,
    display_validation_result,
    get_user_friendly_message,
    is_analysis_error,
    is_known_application_error,
)
from modules.file_validator import ValidationResult
from modules.report_generator import ReportGenerationError
from modules.resume_parser import ResumeExtractionError
from modules.score_calculator import ScoreCalculationError
from modules.section_detector import SectionDetectionError
from modules.semantic_analyzer import SemanticAnalysisError
from modules.skills_dataset import SkillsDatasetError
from modules.skills_extractor import SkillsExtractionError
from modules.text_processor import TextProcessingError


def test_known_application_errors_are_recognized() -> None:
    known_errors = [
        ResumeExtractionError("Resume extraction failed."),
        TextProcessingError("Text processing failed."),
        CandidateExtractionError("Candidate extraction failed."),
        SectionDetectionError("Section detection failed."),
        SkillsExtractionError("Skills extraction failed."),
        SkillsDatasetError("Skills dataset failed."),
        SemanticAnalysisError("Semantic analysis failed."),
        ScoreCalculationError("Score calculation failed."),
        DatabaseError("Database operation failed."),
        ReportGenerationError("Report generation failed."),
    ]

    for error in known_errors:
        assert is_known_application_error(error)
        assert get_user_friendly_message(error) == str(error)


def test_unexpected_errors_use_fallback_message() -> None:
    error = RuntimeError("Internal failure")

    assert not is_known_application_error(error)
    assert classify_error(error) is ErrorCategory.UNEXPECTED
    assert get_user_friendly_message(error) == UNEXPECTED_ERROR_MESSAGE


def test_analysis_errors_are_grouped() -> None:
    error = SemanticAnalysisError(
        "Failed to load local semantic model 'all-MiniLM-L6-v2'."
    )

    assert is_analysis_error(error)
    assert classify_error(error) is ErrorCategory.ANALYSIS


def test_resume_processing_errors_are_classified() -> None:
    error = ResumeExtractionError(
        "No readable text was found in the PDF resume. "
        "Please upload a PDF with selectable text."
    )

    assert classify_error(error) is ErrorCategory.RESUME_PROCESSING
    assert "readable text" in get_user_friendly_message(error).lower()


def test_database_and_report_errors_are_classified() -> None:
    assert classify_error(DatabaseError("Save failed.")) is ErrorCategory.DATABASE
    assert (
        classify_error(ReportGenerationError("PDF failed."))
        is ErrorCategory.REPORT
    )


def test_application_error_tuple_contains_expected_types() -> None:
    assert ResumeExtractionError in APPLICATION_ERRORS
    assert DatabaseError in APPLICATION_ERRORS
    assert ReportGenerationError in APPLICATION_ERRORS
    assert SemanticAnalysisError in ANALYSIS_ERRORS
    assert DatabaseError not in ANALYSIS_ERRORS


def test_display_app_error_uses_streamlit_error() -> None:
    error = DatabaseError("Could not save the analysis report.")

    with patch("modules.error_handler.st.error") as mock_error:
        display_app_error(error)

    mock_error.assert_called_once_with(str(error))


def test_display_app_warning_ignores_blank_messages() -> None:
    with patch("modules.error_handler.st.warning") as mock_warning:
        display_app_warning("   ")

    mock_warning.assert_not_called()


def test_display_validation_result_shows_errors_and_warnings() -> None:
    validation_result = ValidationResult(
        errors=["Please upload a resume in PDF or DOCX format."],
        warnings=["The job description is valid but brief."],
    )

    with patch("modules.error_handler.st.error") as mock_error, patch(
        "modules.error_handler.st.warning"
    ) as mock_warning:
        display_validation_result(validation_result)

    mock_error.assert_called_once_with(
        "Please upload a resume in PDF or DOCX format."
    )
    mock_warning.assert_called_once_with(
        "The job description is valid but brief."
    )


def test_display_missing_report_error_includes_report_id() -> None:
    with patch("modules.error_handler.st.error") as mock_error:
        display_missing_report_error(7)

    mock_error.assert_called_once()
    assert "Report ID: 7" in mock_error.call_args.args[0]


def test_display_unavailable_page_error() -> None:
    with patch("modules.error_handler.st.error") as mock_error:
        display_unavailable_page_error()

    mock_error.assert_called_once()
