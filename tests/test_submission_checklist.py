"""
Module 30 final submission verification tests.

These tests automate the checklist items that can be verified without a
live browser session.
"""

from __future__ import annotations

from pathlib import Path

import pytest

from modules.file_validator import validate_analysis_inputs
from modules.resume_parser import extract_resume_text
from tests.end_to_end_flow import (
    EXPECTED_PROGRESS_LABELS,
    FakeUploadedFile,
    run_end_to_end_analysis_flow,
    verify_end_to_end_flow_result,
)
from tests.sample_resume_factory import (
    SAMPLE_RESUMES_DIR,
    build_sample_resume_files,
    load_sample_resume,
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent
README_PATH = PROJECT_ROOT / "README.md"
SRD_PATH = PROJECT_ROOT / "AI-Based Resume Analyzer.pdf"
SUBMISSION_CHECKLIST_PATH = PROJECT_ROOT / "SUBMISSION_CHECKLIST.md"
DEMO_JOB_DESCRIPTION_PATH = (
    PROJECT_ROOT / "demonstration" / "sample_job_description.txt"
)
RECOMMENDED_RESUME_PATH = (
    PROJECT_ROOT / "tests" / "sample_resumes" / "complete_resume.docx"
)

SUBMISSION_CHECKLIST_ITEMS: tuple[str, ...] = (
    "Application runs successfully",
    "PDF upload works",
    "DOCX upload works",
    "Resume text extraction works",
    "Job description validation works",
    "Skills matching works",
    "ATS score works",
    "Completeness score works",
    "AI similarity score works",
    "Overall score works",
    "Progress bars display correctly",
    "Suggestions display correctly",
    "History is stored in SQLite",
    "PDF report downloads correctly",
    "README file is complete",
    "SRD document is attached",
    "Source code is organized",
    "Sample resume and job description are available for demonstration",
)


REQUIRED_README_SECTIONS: tuple[str, ...] = (
    "## Project Overview",
    "## Main Features",
    "## Technology Stack",
    "## Installation Steps",
    "## Run Command",
    "## Folder Structure",
)

REQUIRED_SOURCE_PATHS: tuple[str, ...] = (
    "app.py",
    "config.py",
    "requirements.txt",
    "modules/analysis_pipeline.py",
    "modules/database.py",
    "modules/report_generator.py",
    "data/skills.json",
    "tests/sample_resumes/complete_resume.docx",
    "tests/sample_resumes/complete_resume.pdf",
    "demonstration/sample_job_description.txt",
)


@pytest.fixture(scope="module", autouse=True)
def _ensure_sample_files() -> None:
    build_sample_resume_files(SAMPLE_RESUMES_DIR)


def test_submission_checklist_document_exists() -> None:
    assert SUBMISSION_CHECKLIST_PATH.exists()

    checklist_text = SUBMISSION_CHECKLIST_PATH.read_text(encoding="utf-8")

    assert "Final Submission Checklist" in checklist_text
    assert "SRD document is attached" in checklist_text


def test_submission_checklist_items_are_documented() -> None:
    assert len(SUBMISSION_CHECKLIST_ITEMS) == 18
    assert "PDF report downloads correctly" in SUBMISSION_CHECKLIST_ITEMS


def test_application_entry_point_imports() -> None:
    import app

    assert callable(app.main)


def test_pdf_and_docx_uploads_are_supported() -> None:
    job_description = DEMO_JOB_DESCRIPTION_PATH.read_text(
        encoding="utf-8"
    )

    pdf_validation = validate_analysis_inputs(
        uploaded_resume=FakeUploadedFile(
            content=load_sample_resume("complete_resume.pdf"),
            name="complete_resume.pdf",
            mime_type="application/pdf",
        ),
        job_title="Junior Python Developer",
        job_description=job_description,
    )
    docx_validation = validate_analysis_inputs(
        uploaded_resume=FakeUploadedFile(
            content=load_sample_resume("complete_resume.docx"),
            name="complete_resume.docx",
            mime_type=(
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
        ),
        job_title="Junior Python Developer",
        job_description=job_description,
    )

    assert pdf_validation.is_valid is True
    assert docx_validation.is_valid is True


def test_resume_text_extraction_works_for_pdf_and_docx() -> None:
    pdf_result = extract_resume_text(
        FakeUploadedFile(
            content=load_sample_resume("complete_resume.pdf"),
            name="complete_resume.pdf",
        )
    )
    docx_result = extract_resume_text(
        FakeUploadedFile(
            content=load_sample_resume("complete_resume.docx"),
            name="complete_resume.docx",
        )
    )

    assert pdf_result.text.strip()
    assert docx_result.text.strip()
    assert "Ali Khan" in pdf_result.text
    assert "Professional Summary" in docx_result.text


def test_full_submission_workflow_passes(tmp_path: Path) -> None:
    job_description = DEMO_JOB_DESCRIPTION_PATH.read_text(
        encoding="utf-8"
    )
    flow_result = run_end_to_end_analysis_flow(
        FakeUploadedFile(
            content=RECOMMENDED_RESUME_PATH.read_bytes(),
            name="complete_resume.docx",
        ),
        "Junior Python Developer",
        job_description,
        tmp_path / "resume_analyzer.db",
    )

    verify_end_to_end_flow_result(flow_result)

    analysis_result = flow_result.analysis_result

    assert analysis_result.skills_match_result.skills_match_score is not None
    assert 0 <= analysis_result.ats_analysis.score <= 100
    assert 0 <= analysis_result.completeness_analysis.score <= 100
    assert 0 <= analysis_result.semantic_analysis.score <= 100
    assert analysis_result.overall_match_result.score is not None
    assert flow_result.progress_labels == EXPECTED_PROGRESS_LABELS
    assert isinstance(
        analysis_result.suggestions_result.suggestions,
        tuple,
    )
    assert flow_result.stored_report.id is not None
    assert flow_result.pdf_bytes.startswith(b"%PDF")


def test_readme_is_complete() -> None:
    readme_text = README_PATH.read_text(encoding="utf-8")

    for section_heading in REQUIRED_README_SECTIONS:
        assert section_heading in readme_text

    assert "streamlit run app.py" in readme_text


def test_srd_document_is_present() -> None:
    assert SRD_PATH.exists()
    assert SRD_PATH.stat().st_size > 0


def test_source_code_is_organized() -> None:
    for relative_path in REQUIRED_SOURCE_PATHS:
        file_path = PROJECT_ROOT / relative_path
        assert file_path.exists(), relative_path
        assert file_path.stat().st_size > 0, relative_path


def test_demo_assets_are_available_for_demonstration() -> None:
    assert RECOMMENDED_RESUME_PATH.exists()
    assert DEMO_JOB_DESCRIPTION_PATH.exists()

    validation_result = validate_analysis_inputs(
        uploaded_resume=FakeUploadedFile(
            content=RECOMMENDED_RESUME_PATH.read_bytes(),
            name="complete_resume.docx",
        ),
        job_title="Junior Python Developer",
        job_description=DEMO_JOB_DESCRIPTION_PATH.read_text(
            encoding="utf-8"
        ),
    )

    assert validation_result.is_valid is True
