"""
Automated tests for Previous Reports page helpers and stored report data.
"""

from pathlib import Path

import numpy as np

from modules.database import (
    StoredAnalysisReport,
    fetch_analysis_reports,
    initialize_database,
    save_analysis_report,
)
from modules.report_view_model import (
    MISSING_VALUE,
    build_report_selection_label,
    build_report_summary_row,
    build_report_summary_rows,
    format_item_list,
    format_optional_score,
    format_optional_text,
)
from tests.test_database import (
    FakeSemanticModel,
    FakeUploadedFile,
    SAMPLE_JOB_DESCRIPTION,
    _create_analysis_result,
)


def _save_sample_report(
    database_path: Path,
    job_title: str,
) -> int:
    return save_analysis_report(
        job_title,
        _create_analysis_result(),
        database_path=database_path,
    )


def test_empty_reports_list_is_handled() -> None:
    summary_rows = build_report_summary_rows(())

    assert summary_rows == []


def test_summary_rows_contain_expected_fields(tmp_path: Path) -> None:
    database_path = tmp_path / "resume_analyzer.db"

    report_id = _save_sample_report(
        database_path,
        "Junior Python Developer",
    )
    reports = fetch_analysis_reports(database_path=database_path)
    summary_rows = build_report_summary_rows(reports)

    assert len(summary_rows) == 1

    row = summary_rows[0]

    assert row["Report ID"] == str(report_id)
    assert row["Candidate Name"] == "Ali Khan"
    assert row["Resume Filename"] == "ali_khan_resume.docx"
    assert row["Job Title"] == "Junior Python Developer"
    assert row["Estimated ATS Score"].endswith("%")
    assert row["Analysis Date"]


def test_missing_overall_score_is_formatted_safely() -> None:
    report = StoredAnalysisReport(
        id=1,
        candidate_name="Ali Khan",
        resume_filename="resume.docx",
        job_title="Junior Python Developer",
        overall_score=None,
        ats_score=85.0,
        skills_score=None,
        completeness_score=90.0,
        semantic_score=72.5,
        matched_skills=("python",),
        missing_skills=("aws",),
        available_sections=("Skills",),
        missing_sections=("Projects",),
        ats_warnings=(),
        suggestions=("Add a portfolio URL if available.",),
        analysis_date="2026-05-31T12:00:00+00:00",
    )

    row = build_report_summary_row(report)

    assert row["Overall Score"] == MISSING_VALUE
    assert row["Skills Score"] == MISSING_VALUE
    assert format_optional_text(None) == MISSING_VALUE


def test_details_contain_skills_and_suggestions() -> None:
    report = StoredAnalysisReport(
        id=2,
        candidate_name="Ali Khan",
        resume_filename="resume.docx",
        job_title="Backend Engineer",
        overall_score=78.0,
        ats_score=85.0,
        skills_score=70.0,
        completeness_score=90.0,
        semantic_score=72.5,
        matched_skills=("python", "git"),
        missing_skills=("aws",),
        available_sections=("Skills", "Education"),
        missing_sections=("Projects",),
        ats_warnings=("Example ATS warning.",),
        suggestions=("Review missing skills carefully.",),
        analysis_date="2026-05-31T12:00:00+00:00",
    )

    matched_skills = format_item_list(report.matched_skills)
    missing_skills = format_item_list(report.missing_skills)
    suggestions = format_item_list(report.suggestions)

    assert matched_skills == ["python", "git"]
    assert missing_skills == ["aws"]
    assert suggestions == ["Review missing skills carefully."]


def test_newest_record_appears_first(tmp_path: Path) -> None:
    database_path = tmp_path / "resume_analyzer.db"

    _save_sample_report(database_path, "First Role")
    latest_id = _save_sample_report(database_path, "Latest Role")

    reports = fetch_analysis_reports(database_path=database_path)
    summary_rows = build_report_summary_rows(reports)

    assert summary_rows[0]["Report ID"] == str(latest_id)
    assert summary_rows[0]["Job Title"] == "Latest Role"
    assert summary_rows[1]["Job Title"] == "First Role"


def test_report_selection_label_is_readable() -> None:
    report = StoredAnalysisReport(
        id=5,
        candidate_name="Ali Khan",
        resume_filename="resume.docx",
        job_title="Junior Python Developer",
        overall_score=80.0,
        ats_score=85.0,
        skills_score=75.0,
        completeness_score=90.0,
        semantic_score=72.5,
        matched_skills=(),
        missing_skills=(),
        available_sections=(),
        missing_sections=(),
        ats_warnings=(),
        suggestions=(),
        analysis_date="2026-05-31T12:00:00+00:00",
    )

    label = build_report_selection_label(report)

    assert label == "Report #5 - Ali Khan - Junior Python Developer"


def test_format_optional_score_handles_integers() -> None:
    assert format_optional_score(85.0, decimals=0) == "85%"
    assert format_optional_score(72.63) == "72.63%"
