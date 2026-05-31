"""
Format stored analysis reports for the Previous Reports page.

Module 20 provides display helpers only.
Module 27 adds shared dashboard score-formatting helpers.
PDF report generation is intentionally excluded.
"""

from __future__ import annotations

from modules.database import StoredAnalysisReport


MISSING_VALUE = "Not available"
SCORE_NOT_CALCULATED = "Not calculated"


def format_dashboard_score(
    score: float | int | None,
    *,
    decimals: int = 2,
) -> str:
    """
    Format a score metric for the live analysis dashboard.
    """
    if score is None:
        return SCORE_NOT_CALCULATED

    if decimals == 0:
        return f"{int(score)}%"

    return f"{float(score):.{decimals}f}%"


def score_to_progress_fraction(score: float | int | None) -> float:
    """
    Convert a percentage score into a safe Streamlit progress value.
    """
    if score is None:
        return 0.0

    return max(0.0, min(1.0, float(score) / 100.0))


def format_optional_score(
    score: float | None,
    *,
    decimals: int = 2,
) -> str:
    """
    Format an optional numeric score for display.
    """
    if score is None:
        return MISSING_VALUE

    if decimals == 0:
        return f"{int(score)}%"

    return f"{float(score):.{decimals}f}%"


def format_optional_text(value: str | None) -> str:
    """
    Format optional text values for display.
    """
    if value is None:
        return MISSING_VALUE

    cleaned_value = value.strip()

    if not cleaned_value:
        return MISSING_VALUE

    return cleaned_value


def build_report_summary_row(
    report: StoredAnalysisReport,
) -> dict[str, str]:
    """
    Build one summary-table row for a stored report.
    """
    return {
        "Report ID": str(report.id),
        "Candidate Name": format_optional_text(report.candidate_name),
        "Resume Filename": report.resume_filename,
        "Job Title": report.job_title,
        "Overall Score": format_optional_score(report.overall_score),
        "Estimated ATS Score": format_optional_score(
            report.ats_score,
            decimals=0,
        ),
        "Skills Score": format_optional_score(report.skills_score),
        "Completeness Score": format_optional_score(
            report.completeness_score,
            decimals=0,
        ),
        "Semantic Score": format_optional_score(report.semantic_score),
        "Analysis Date": report.analysis_date,
    }


def build_report_summary_rows(
    reports: tuple[StoredAnalysisReport, ...],
) -> list[dict[str, str]]:
    """
    Build summary-table rows for stored reports.
    """
    return [
        build_report_summary_row(report)
        for report in reports
    ]


def build_report_selection_label(
    report: StoredAnalysisReport,
) -> str:
    """
    Build a readable selectbox label for one stored report.
    """
    candidate_name = format_optional_text(report.candidate_name)

    return (
        f"Report #{report.id} - {candidate_name} - "
        f"{report.job_title}"
    )


def format_item_list(
    items: tuple[str, ...],
) -> list[str]:
    """
    Return a safe list of display items for report details.
    """
    if not items:
        return [MISSING_VALUE]

    return list(items)
