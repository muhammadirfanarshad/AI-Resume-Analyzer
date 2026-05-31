"""
End-to-end flow helpers for Module 26 user-journey testing.

These helpers simulate the Analyze Resume workflow without requiring a
live Streamlit browser session.
"""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO

import numpy as np
from pypdf import PdfReader

from config import AI_DISCLAIMER, ATS_DISCLAIMER, SKILLS_RESPONSIBILITY_NOTE
from modules.analysis_pipeline import ResumeAnalysisResult, analyze_resume
from modules.database import (
    StoredAnalysisReport,
    fetch_analysis_report_by_id,
    initialize_database,
    save_analysis_report,
)
from modules.file_validator import validate_analysis_inputs
from modules.report_generator import (
    create_pdf_report_data_from_analysis,
    generate_pdf_report,
)


END_TO_END_USER_JOURNEY_STEPS: tuple[str, ...] = (
    "Open application",
    "Upload valid resume",
    "Enter job title",
    "Paste job description",
    "Click Analyze Resume",
    "Confirm progress indicators appear",
    "Verify multiple scores",
    "Verify matched and missing skills",
    "Verify suggestions",
    "Confirm history record is stored",
    "Download PDF report",
    "Open downloaded PDF and verify content",
)

EXPECTED_PROGRESS_LABELS: tuple[str, ...] = (
    "Extracting resume text...",
    "Cleaning resume text...",
    "Cleaning job description...",
    "Extracting candidate information...",
    "Detecting resume sections...",
    "Extracting resume skills...",
    "Extracting required job skills...",
    "Comparing matched and missing skills...",
    "Calculating resume completeness score...",
    "Calculating estimated ATS compatibility score...",
    "Running local AI semantic analysis...",
    "Calculating overall match score...",
    "Generating improvement suggestions...",
)


class FakeUploadedFile(BytesIO):
    """
    Minimal uploaded-file object for end-to-end tests.
    """

    def __init__(
        self,
        content: bytes,
        name: str,
        mime_type: str = "application/octet-stream",
    ) -> None:
        super().__init__(content)
        self.name = name
        self.type = mime_type
        self.size = len(content)


class FakeSemanticModel:
    """
    Provide deterministic embeddings for offline end-to-end tests.
    """

    def __init__(self, embeddings: np.ndarray) -> None:
        self.embeddings = embeddings

    def encode(self, texts: list[str]) -> np.ndarray:
        return self.embeddings


@dataclass(frozen=True)
class EndToEndFlowResult:
    """
    Store artifacts produced by the simulated user journey.
    """

    job_title: str
    progress_labels: tuple[str, ...]
    analysis_result: ResumeAnalysisResult
    stored_report: StoredAnalysisReport
    pdf_bytes: bytes
    pdf_text: str


def extract_pdf_text(pdf_bytes: bytes) -> str:
    """
    Extract readable text from generated PDF bytes.
    """
    reader = PdfReader(BytesIO(pdf_bytes))
    text_blocks: list[str] = []

    for page in reader.pages:
        text_blocks.append(page.extract_text() or "")

    return "\n".join(text_blocks)


def run_end_to_end_analysis_flow(
    uploaded_resume: FakeUploadedFile,
    job_title: str,
    job_description: str,
    database_path,
) -> EndToEndFlowResult:
    """
    Simulate the full resume-analysis user journey in one workflow.
    """
    validation_result = validate_analysis_inputs(
        uploaded_resume=uploaded_resume,
        job_title=job_title,
        job_description=job_description,
    )

    if not validation_result.is_valid:
        raise ValueError(
            "End-to-end inputs are invalid: "
            + " ".join(validation_result.errors)
        )

    progress_labels: list[str] = []

    def record_progress(step_label: str, progress_value: float) -> None:
        progress_labels.append(step_label)

    analysis_result = analyze_resume(
        uploaded_resume,
        job_description,
        semantic_model=FakeSemanticModel(
            np.array(
                [
                    [1.0, 0.0, 0.0],
                    [0.9, 0.1, 0.0],
                ]
            )
        ),
        progress_callback=record_progress,
    )

    initialize_database(database_path)
    report_id = save_analysis_report(
        job_title.strip(),
        analysis_result,
        database_path=database_path,
    )
    stored_report = fetch_analysis_report_by_id(
        report_id,
        database_path=database_path,
    )

    if stored_report is None:
        raise ValueError(
            f"Saved analysis report #{report_id} could not be fetched."
        )

    report_data = create_pdf_report_data_from_analysis(
        analysis_result,
        job_title.strip(),
    )
    pdf_bytes = generate_pdf_report(report_data)
    pdf_text = extract_pdf_text(pdf_bytes)

    return EndToEndFlowResult(
        job_title=job_title.strip(),
        progress_labels=tuple(progress_labels),
        analysis_result=analysis_result,
        stored_report=stored_report,
        pdf_bytes=pdf_bytes,
        pdf_text=pdf_text,
    )


def verify_end_to_end_flow_result(result: EndToEndFlowResult) -> None:
    """
    Validate that an end-to-end flow result matches Module 26 expectations.
    """
    analysis_result = result.analysis_result

    for progress_label in EXPECTED_PROGRESS_LABELS:
        if progress_label not in result.progress_labels:
            raise AssertionError(
                f"Missing progress label: {progress_label}"
            )

    assert analysis_result.overall_match_result.can_display_score
    assert analysis_result.overall_match_result.score is not None
    assert 0 <= analysis_result.ats_analysis.score <= 100
    assert analysis_result.skills_match_result.skills_match_score is not None
    assert 0 <= analysis_result.completeness_analysis.score <= 100
    assert 0 <= analysis_result.semantic_analysis.score <= 100

    assert analysis_result.skills_match_result.matched_count > 0
    assert isinstance(analysis_result.skills_match_result.matched_skills, tuple)
    assert isinstance(analysis_result.skills_match_result.missing_skills, tuple)

    assert isinstance(
        analysis_result.suggestions_result.suggestions,
        tuple,
    )

    assert result.stored_report.job_title == result.job_title
    assert result.stored_report.overall_score is not None
    assert result.stored_report.analysis_date

    assert result.pdf_bytes.startswith(b"%PDF")
    assert "Resume Analysis Report" in result.pdf_text
    assert result.job_title in result.pdf_text
    assert ATS_DISCLAIMER in result.pdf_text
    assert AI_DISCLAIMER in result.pdf_text
    assert SKILLS_RESPONSIBILITY_NOTE in result.pdf_text
