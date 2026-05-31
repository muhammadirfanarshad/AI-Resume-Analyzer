"""
Generate downloadable PDF analysis reports.

Module 21 creates in-memory ReportLab PDF reports only.
Central error handling lives in modules/error_handler.py.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from io import BytesIO
import re

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    ListFlowable,
    ListItem,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
)

from config import (
    AI_DISCLAIMER,
    APP_TITLE,
    ATS_DISCLAIMER,
    PRIVACY_NOTE,
    SKILLS_RESPONSIBILITY_NOTE,
)
from modules.analysis_pipeline import ResumeAnalysisResult
from modules.database import StoredAnalysisReport


class ReportGenerationError(Exception):
    """
    Raised when a PDF report cannot be generated safely.
    """


@dataclass(frozen=True)
class PDFReportData:
    """
    Store the content required to generate a PDF analysis report.
    """

    candidate_name: str | None
    resume_filename: str
    job_title: str
    analysis_date: str
    overall_score: float | None
    ats_score: float
    skills_score: float | None
    completeness_score: float
    semantic_score: float
    matched_skills: tuple[str, ...]
    missing_skills: tuple[str, ...]
    available_sections: tuple[str, ...]
    missing_sections: tuple[str, ...]
    ats_checks: tuple[str, ...]
    ats_warnings: tuple[str, ...]
    suggestions: tuple[str, ...]


def _format_optional_score(
    score: float | None,
    *,
    decimals: int = 2,
) -> str:
    """
    Format an optional score for PDF display.
    """
    if score is None:
        return "Not available"

    if decimals == 0:
        return f"{int(score)}%"

    return f"{float(score):.{decimals}f}%"


def _format_optional_text(value: str | None) -> str:
    """
    Format optional text values for PDF display.
    """
    if value is None or not value.strip():
        return "Not available"

    return value.strip()


def _escape_pdf_text(value: str) -> str:
    """
    Escape text for ReportLab Paragraph markup.
    """
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def _build_list_flowable(
    items: tuple[str, ...],
    *,
    empty_message: str,
) -> ListFlowable:
    """
    Build a bullet list flowable for PDF content.
    """
    display_items = list(items) if items else [empty_message]

    return ListFlowable(
        [
            ListItem(
                Paragraph(
                    _escape_pdf_text(item),
                    getSampleStyleSheet()["BodyText"],
                )
            )
            for item in display_items
        ],
        bulletType="bullet",
        leftIndent=18,
    )


def sanitize_download_filename(report_data: PDFReportData) -> str:
    """
    Build a download-safe PDF filename.
    """
    name_source = report_data.candidate_name

    if not name_source or not name_source.strip():
        name_source = report_data.resume_filename.rsplit(".", 1)[0]

    safe_name = re.sub(
        r"[^A-Za-z0-9]+",
        "_",
        name_source.strip().lower(),
    ).strip("_")

    if not safe_name:
        safe_name = "resume"

    date_part = report_data.analysis_date[:10].replace("-", "")

    if not date_part:
        date_part = datetime.now(timezone.utc).strftime("%Y%m%d")

    return f"resume_analysis_{safe_name}_{date_part}.pdf"


def create_pdf_report_data_from_analysis(
    analysis_result: ResumeAnalysisResult,
    job_title: str,
) -> PDFReportData:
    """
    Convert a live analysis result into PDF report data.
    """
    cleaned_job_title = job_title.strip()

    if not cleaned_job_title:
        raise ReportGenerationError(
            "Job title is required to generate a PDF report."
        )

    suggestion_messages = tuple(
        suggestion.message
        for suggestion in analysis_result.suggestions_result.suggestions
    )
    ats_checks = tuple(
        (
            f"{check.label}: "
            f"{'Passed' if check.passed else 'Failed'} "
            f"({check.earned_points}/{check.maximum_points})"
        )
        for check in analysis_result.ats_analysis.checks
    )

    return PDFReportData(
        candidate_name=analysis_result.candidate_information.name,
        resume_filename=analysis_result.extraction_result.source_name,
        job_title=cleaned_job_title,
        analysis_date=datetime.now(timezone.utc).isoformat(),
        overall_score=analysis_result.overall_match_result.score,
        ats_score=float(analysis_result.ats_analysis.score),
        skills_score=analysis_result.skills_match_result.skills_match_score,
        completeness_score=float(
            analysis_result.completeness_analysis.score
        ),
        semantic_score=float(analysis_result.semantic_analysis.score),
        matched_skills=analysis_result.skills_match_result.matched_skills,
        missing_skills=analysis_result.skills_match_result.missing_skills,
        available_sections=(
            analysis_result.completeness_analysis.available_sections
        ),
        missing_sections=(
            analysis_result.completeness_analysis.missing_sections
        ),
        ats_checks=ats_checks,
        ats_warnings=analysis_result.ats_analysis.warnings,
        suggestions=suggestion_messages,
    )


def create_pdf_report_data_from_stored_report(
    report: StoredAnalysisReport,
) -> PDFReportData:
    """
    Convert a stored SQLite report into PDF report data.
    """
    return PDFReportData(
        candidate_name=report.candidate_name,
        resume_filename=report.resume_filename,
        job_title=report.job_title,
        analysis_date=report.analysis_date,
        overall_score=report.overall_score,
        ats_score=report.ats_score,
        skills_score=report.skills_score,
        completeness_score=report.completeness_score,
        semantic_score=report.semantic_score,
        matched_skills=report.matched_skills,
        missing_skills=report.missing_skills,
        available_sections=report.available_sections,
        missing_sections=report.missing_sections,
        ats_checks=(),
        ats_warnings=report.ats_warnings,
        suggestions=report.suggestions,
    )


def generate_pdf_report(report_data: PDFReportData) -> bytes:
    """
    Generate a PDF analysis report in memory.
    """
    buffer = BytesIO()

    try:
        document = SimpleDocTemplate(
            buffer,
            pagesize=letter,
            leftMargin=0.75 * inch,
            rightMargin=0.75 * inch,
            topMargin=0.75 * inch,
            bottomMargin=0.75 * inch,
            title="Resume Analysis Report",
        )

        styles = getSampleStyleSheet()
        heading_style = styles["Heading2"]
        body_style = styles["BodyText"]
        disclaimer_style = ParagraphStyle(
            "Disclaimer",
            parent=body_style,
            fontSize=9,
            leading=12,
        )

        story = [
            Paragraph(_escape_pdf_text(APP_TITLE), styles["Title"]),
            Paragraph("Resume Analysis Report", styles["Heading1"]),
            Spacer(1, 0.2 * inch),
            Paragraph(
                (
                    f"<b>Candidate Name:</b> "
                    f"{_escape_pdf_text(_format_optional_text(report_data.candidate_name))}"
                ),
                body_style,
            ),
            Paragraph(
                (
                    f"<b>Resume Filename:</b> "
                    f"{_escape_pdf_text(report_data.resume_filename)}"
                ),
                body_style,
            ),
            Paragraph(
                (
                    f"<b>Target Job Title:</b> "
                    f"{_escape_pdf_text(report_data.job_title)}"
                ),
                body_style,
            ),
            Paragraph(
                (
                    f"<b>Analysis Date:</b> "
                    f"{_escape_pdf_text(report_data.analysis_date)}"
                ),
                body_style,
            ),
            Spacer(1, 0.2 * inch),
            Paragraph("Scores", heading_style),
            Paragraph(
                (
                    f"Overall Match Score: "
                    f"{_format_optional_score(report_data.overall_score)}"
                ),
                body_style,
            ),
            Paragraph(
                (
                    "Estimated ATS Compatibility Score: "
                    f"{_format_optional_score(report_data.ats_score, decimals=0)}"
                ),
                body_style,
            ),
            Paragraph(
                (
                    f"Skills Match Score: "
                    f"{_format_optional_score(report_data.skills_score)}"
                ),
                body_style,
            ),
            Paragraph(
                (
                    "Resume Completeness Score: "
                    f"{_format_optional_score(report_data.completeness_score, decimals=0)}"
                ),
                body_style,
            ),
            Paragraph(
                (
                    "AI Semantic Similarity Score: "
                    f"{_format_optional_score(report_data.semantic_score)}"
                ),
                body_style,
            ),
            Spacer(1, 0.2 * inch),
            Paragraph("Matched Skills", heading_style),
            _build_list_flowable(
                report_data.matched_skills,
                empty_message="None detected",
            ),
            Spacer(1, 0.15 * inch),
            Paragraph("Missing Skills", heading_style),
            _build_list_flowable(
                report_data.missing_skills,
                empty_message="None detected",
            ),
            Spacer(1, 0.15 * inch),
            Paragraph("Available Sections", heading_style),
            _build_list_flowable(
                report_data.available_sections,
                empty_message="None detected",
            ),
            Spacer(1, 0.15 * inch),
            Paragraph("Missing Sections", heading_style),
            _build_list_flowable(
                report_data.missing_sections,
                empty_message="None detected",
            ),
            Spacer(1, 0.15 * inch),
            Paragraph("ATS Checks", heading_style),
            _build_list_flowable(
                report_data.ats_checks,
                empty_message="None detected",
            ),
            Spacer(1, 0.15 * inch),
            Paragraph("ATS Warnings", heading_style),
            _build_list_flowable(
                report_data.ats_warnings,
                empty_message="No warnings",
            ),
            Spacer(1, 0.15 * inch),
            Paragraph("Suggestions", heading_style),
            _build_list_flowable(
                report_data.suggestions,
                empty_message="None detected",
            ),
            Spacer(1, 0.25 * inch),
            Paragraph("Important Notes", heading_style),
            Paragraph(_escape_pdf_text(ATS_DISCLAIMER), disclaimer_style),
            Spacer(1, 0.1 * inch),
            Paragraph(_escape_pdf_text(AI_DISCLAIMER), disclaimer_style),
            Spacer(1, 0.1 * inch),
            Paragraph(
                _escape_pdf_text(SKILLS_RESPONSIBILITY_NOTE),
                disclaimer_style,
            ),
            Spacer(1, 0.1 * inch),
            Paragraph(_escape_pdf_text(PRIVACY_NOTE), disclaimer_style),
        ]

        document.build(story)
        pdf_bytes = buffer.getvalue()
    except Exception as error:
        raise ReportGenerationError(
            f"Could not generate PDF report: {error}"
        ) from error

    if not pdf_bytes.startswith(b"%PDF"):
        raise ReportGenerationError(
            "Generated PDF output did not start with the expected PDF header."
        )

    return pdf_bytes
