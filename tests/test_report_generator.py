"""
Automated tests for PDF report generation.
"""

from datetime import datetime, timezone

import pytest

from modules.database import StoredAnalysisReport
from modules.report_generator import (
    PDFReportData,
    ReportGenerationError,
    create_pdf_report_data_from_analysis,
    create_pdf_report_data_from_stored_report,
    generate_pdf_report,
    sanitize_download_filename,
)
from tests.test_database import _create_analysis_result


def _sample_report_data(
    *,
    overall_score: float | None = 78.0,
    skills_score: float | None = 70.0,
    matched_skills: tuple[str, ...] = ("python", "git"),
    missing_skills: tuple[str, ...] = ("aws",),
    available_sections: tuple[str, ...] = ("Skills",),
    missing_sections: tuple[str, ...] = ("Projects",),
    ats_checks: tuple[str, ...] = ("Email address found: Passed (5/5)",),
    ats_warnings: tuple[str, ...] = (),
    suggestions: tuple[str, ...] = ("Add measurable achievements.",),
) -> PDFReportData:
    return PDFReportData(
        candidate_name="Ali Khan",
        resume_filename="ali_khan_resume.docx",
        job_title="Junior Python Developer",
        analysis_date="2026-05-31T12:00:00+00:00",
        overall_score=overall_score,
        ats_score=85.0,
        skills_score=skills_score,
        completeness_score=90.0,
        semantic_score=72.63,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        available_sections=available_sections,
        missing_sections=missing_sections,
        ats_checks=ats_checks,
        ats_warnings=ats_warnings,
        suggestions=suggestions,
    )


def test_pdf_bytes_are_generated() -> None:
    pdf_bytes = generate_pdf_report(_sample_report_data())

    assert isinstance(pdf_bytes, bytes)
    assert len(pdf_bytes) > 0


def test_pdf_bytes_start_with_pdf_header() -> None:
    pdf_bytes = generate_pdf_report(_sample_report_data())

    assert pdf_bytes.startswith(b"%PDF")


def test_report_generation_handles_missing_optional_scores() -> None:
    pdf_bytes = generate_pdf_report(
        _sample_report_data(
            overall_score=None,
            skills_score=None,
        )
    )

    assert pdf_bytes.startswith(b"%PDF")


def test_empty_lists_do_not_crash_pdf_generation() -> None:
    pdf_bytes = generate_pdf_report(
        _sample_report_data(
            matched_skills=(),
            missing_skills=(),
            available_sections=(),
            missing_sections=(),
            ats_checks=(),
            ats_warnings=(),
            suggestions=(),
        )
    )

    assert pdf_bytes.startswith(b"%PDF")


def test_stored_report_converter_works() -> None:
    stored_report = StoredAnalysisReport(
        id=1,
        candidate_name="Ali Khan",
        resume_filename="resume.docx",
        job_title="Backend Engineer",
        overall_score=80.0,
        ats_score=85.0,
        skills_score=75.0,
        completeness_score=90.0,
        semantic_score=72.5,
        matched_skills=("python",),
        missing_skills=("aws",),
        available_sections=("Skills",),
        missing_sections=("Projects",),
        ats_warnings=("Example warning.",),
        suggestions=("Review missing skills carefully.",),
        analysis_date="2026-05-31T12:00:00+00:00",
    )

    report_data = create_pdf_report_data_from_stored_report(stored_report)
    pdf_bytes = generate_pdf_report(report_data)

    assert report_data.job_title == "Backend Engineer"
    assert report_data.ats_checks == ()
    assert pdf_bytes.startswith(b"%PDF")


def test_current_analysis_converter_works() -> None:
    analysis_result = _create_analysis_result()

    report_data = create_pdf_report_data_from_analysis(
        analysis_result,
        "Junior Python Developer",
    )
    pdf_bytes = generate_pdf_report(report_data)

    assert report_data.resume_filename == "ali_khan_resume.docx"
    assert len(report_data.ats_checks) > 0
    assert pdf_bytes.startswith(b"%PDF")


def test_sanitized_filenames_are_safe() -> None:
    filename = sanitize_download_filename(
        _sample_report_data()
    )

    assert filename == "resume_analysis_ali_khan_20260531.pdf"
    assert " " not in filename
    assert filename.endswith(".pdf")


def test_sanitized_filename_uses_resume_name_when_candidate_missing() -> None:
    filename = sanitize_download_filename(
        PDFReportData(
            candidate_name=None,
            resume_filename="My Resume File.docx",
            job_title="Developer",
            analysis_date=datetime.now(timezone.utc).isoformat(),
            overall_score=None,
            ats_score=80.0,
            skills_score=None,
            completeness_score=90.0,
            semantic_score=70.0,
            matched_skills=(),
            missing_skills=(),
            available_sections=(),
            missing_sections=(),
            ats_checks=(),
            ats_warnings=(),
            suggestions=(),
        )
    )

    assert filename.startswith("resume_analysis_my_resume_file_")


def test_empty_job_title_is_rejected_for_analysis_converter() -> None:
    analysis_result = _create_analysis_result()

    with pytest.raises(
        ReportGenerationError,
        match="Job title is required",
    ):
        create_pdf_report_data_from_analysis(
            analysis_result,
            "   ",
        )
