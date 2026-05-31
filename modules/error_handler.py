"""
Centralize user-facing error and warning messages for the Streamlit app.

Module 22 prevents crashes and displays useful messages.
User guidance and disclaimers live in modules/user_guidance.py.
"""

from __future__ import annotations

from enum import Enum

import streamlit as st

from modules.candidate_extractor import CandidateExtractionError
from modules.database import DatabaseError
from modules.file_validator import ValidationResult
from modules.report_generator import ReportGenerationError
from modules.resume_parser import ResumeExtractionError
from modules.score_calculator import ScoreCalculationError
from modules.section_detector import SectionDetectionError
from modules.semantic_analyzer import SemanticAnalysisError
from modules.skills_dataset import SkillsDatasetError
from modules.skills_extractor import SkillsExtractionError
from modules.text_processor import TextProcessingError


class ErrorCategory(str, Enum):
    """
    Group application errors for consistent handling.
    """

    VALIDATION = "validation"
    RESUME_PROCESSING = "resume_processing"
    ANALYSIS = "analysis"
    DATABASE = "database"
    REPORT = "report"
    UNEXPECTED = "unexpected"


UNEXPECTED_ERROR_MESSAGE = (
    "An unexpected error occurred while processing your request. "
    "Please review your inputs and try again."
)

MISSING_REPORT_ERROR_MESSAGE = (
    "The selected analysis report could not be loaded."
)

UNAVAILABLE_PAGE_ERROR_MESSAGE = (
    "The selected page is not available."
)

APPLICATION_ERRORS: tuple[type[Exception], ...] = (
    ResumeExtractionError,
    TextProcessingError,
    CandidateExtractionError,
    SectionDetectionError,
    SkillsExtractionError,
    SkillsDatasetError,
    SemanticAnalysisError,
    ScoreCalculationError,
    DatabaseError,
    ReportGenerationError,
)

ANALYSIS_ERRORS: tuple[type[Exception], ...] = (
    ResumeExtractionError,
    TextProcessingError,
    CandidateExtractionError,
    SectionDetectionError,
    SkillsExtractionError,
    SkillsDatasetError,
    SemanticAnalysisError,
    ScoreCalculationError,
)


def is_known_application_error(error: Exception) -> bool:
    """
    Return True when the error belongs to a known application exception.
    """
    return isinstance(error, APPLICATION_ERRORS)


def is_analysis_error(error: Exception) -> bool:
    """
    Return True when the error occurred during resume analysis.
    """
    return isinstance(error, ANALYSIS_ERRORS)


def classify_error(error: Exception) -> ErrorCategory:
    """
    Classify an exception into a high-level error category.
    """
    if isinstance(error, ResumeExtractionError):
        return ErrorCategory.RESUME_PROCESSING

    if isinstance(error, TextProcessingError):
        return ErrorCategory.RESUME_PROCESSING

    if isinstance(error, DatabaseError):
        return ErrorCategory.DATABASE

    if isinstance(error, ReportGenerationError):
        return ErrorCategory.REPORT

    if isinstance(error, ANALYSIS_ERRORS):
        return ErrorCategory.ANALYSIS

    return ErrorCategory.UNEXPECTED


def get_user_friendly_message(error: Exception) -> str:
    """
    Convert an exception into a safe user-facing message.
    """
    if is_known_application_error(error):
        return str(error)

    return UNEXPECTED_ERROR_MESSAGE


def display_app_error(error: Exception) -> None:
    """
    Display a user-friendly Streamlit error message.
    """
    st.error(get_user_friendly_message(error))


def display_app_warning(message: str) -> None:
    """
    Display a user-facing Streamlit warning message.
    """
    cleaned_message = message.strip()

    if cleaned_message:
        st.warning(cleaned_message)


def display_validation_result(validation_result: ValidationResult) -> None:
    """
    Display validation errors and warnings from form validation.
    """
    for error_message in validation_result.errors:
        st.error(error_message)

    for warning_message in validation_result.warnings:
        st.warning(warning_message)


def display_missing_report_error(report_id: int) -> None:
    """
    Display an error when a stored report cannot be loaded.
    """
    st.error(f"{MISSING_REPORT_ERROR_MESSAGE} Report ID: {report_id}")


def display_unavailable_page_error() -> None:
    """
    Display an error when navigation selects an unsupported page.
    """
    st.error(UNAVAILABLE_PAGE_ERROR_MESSAGE)
