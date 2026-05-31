"""
Module 26 end-to-end tests for the full resume-analysis user journey.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from tests.end_to_end_flow import (
    END_TO_END_USER_JOURNEY_STEPS,
    EXPECTED_PROGRESS_LABELS,
    FakeUploadedFile,
    run_end_to_end_analysis_flow,
    verify_end_to_end_flow_result,
)
from tests.sample_resume_factory import (
    SAMPLE_JOB_DESCRIPTION,
    SAMPLE_RESUMES_DIR,
    build_sample_resume_files,
    load_sample_resume,
)


@pytest.fixture(scope="module", autouse=True)
def _ensure_sample_resume_files() -> None:
    """
    Ensure Module 24 sample files exist before end-to-end tests run.
    """
    build_sample_resume_files(SAMPLE_RESUMES_DIR)


def test_end_to_end_user_journey_steps_are_documented() -> None:
    assert len(END_TO_END_USER_JOURNEY_STEPS) == 12
    assert END_TO_END_USER_JOURNEY_STEPS[0] == "Open application"
    assert END_TO_END_USER_JOURNEY_STEPS[-1] == (
        "Open downloaded PDF and verify content"
    )


def test_end_to_end_user_journey_with_docx_resume(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "resume_analyzer.db"
    job_title = "Junior Python Developer"

    flow_result = run_end_to_end_analysis_flow(
        FakeUploadedFile(
            content=load_sample_resume("complete_resume.docx"),
            name="complete_resume.docx",
            mime_type=(
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
        ),
        job_title,
        SAMPLE_JOB_DESCRIPTION,
        database_path,
    )

    verify_end_to_end_flow_result(flow_result)

    assert flow_result.analysis_result.extraction_result.source_name == (
        "complete_resume.docx"
    )
    assert "Ali Khan" in flow_result.pdf_text
    assert len(flow_result.progress_labels) == len(EXPECTED_PROGRESS_LABELS)


def test_end_to_end_user_journey_with_pdf_resume(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "resume_analyzer.db"
    job_title = "Backend Python Developer"

    flow_result = run_end_to_end_analysis_flow(
        FakeUploadedFile(
            content=load_sample_resume("complete_resume.pdf"),
            name="complete_resume.pdf",
            mime_type="application/pdf",
        ),
        job_title,
        SAMPLE_JOB_DESCRIPTION,
        database_path,
    )

    verify_end_to_end_flow_result(flow_result)

    assert flow_result.analysis_result.extraction_result.file_type == "pdf"
    assert flow_result.stored_report.resume_filename == "complete_resume.pdf"


def test_end_to_end_flow_rejects_invalid_upload_before_analysis(
    tmp_path: Path,
) -> None:
    with pytest.raises(ValueError, match="End-to-end inputs are invalid"):
        run_end_to_end_analysis_flow(
            FakeUploadedFile(
                content=load_sample_resume("invalid_image.jpg"),
                name="invalid_image.jpg",
                mime_type="image/jpeg",
            ),
            "Junior Python Developer",
            SAMPLE_JOB_DESCRIPTION,
            tmp_path / "resume_analyzer.db",
        )
