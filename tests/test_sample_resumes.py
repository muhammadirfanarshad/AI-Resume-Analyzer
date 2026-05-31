"""
Automated tests for local sample resume files.
"""

from io import BytesIO

import pytest

from modules.candidate_extractor import extract_candidate_information
from modules.file_validator import validate_resume_file
from modules.resume_parser import ResumeExtractionError, extract_resume_text
from modules.score_calculator import calculate_skills_match
from modules.section_detector import detect_resume_sections
from modules.skills_extractor import extract_skills
from modules.text_processor import process_text
from tests.sample_resume_factory import (
    REQUIRED_SAMPLE_FILES,
    SAMPLE_JOB_DESCRIPTION,
    SAMPLE_RESUMES_DIR,
    build_sample_resume_files,
    ensure_sample_resume_files_exist,
    load_sample_resume,
    sample_resume_path,
)


class FakeUploadedFile(BytesIO):
    """
    Minimal uploaded-file object for sample resume tests.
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


@pytest.fixture(scope="session", autouse=True)
def _ensure_sample_files() -> None:
    """
    Create sample resume files before the test session runs.
    """
    build_sample_resume_files(SAMPLE_RESUMES_DIR)


def test_required_sample_files_exist() -> None:
    paths = ensure_sample_resume_files_exist()

    assert set(paths) == set(REQUIRED_SAMPLE_FILES)

    for filename in REQUIRED_SAMPLE_FILES:
        assert sample_resume_path(filename).exists()
        assert sample_resume_path(filename).stat().st_size > 0


def test_complete_pdf_resume_extracts_text() -> None:
    uploaded_file = FakeUploadedFile(
        content=load_sample_resume("complete_resume.pdf"),
        name="complete_resume.pdf",
        mime_type="application/pdf",
    )

    result = extract_resume_text(uploaded_file)

    assert result.file_type == "pdf"
    assert "Ali Khan" in result.text
    assert "Python" in result.text


def test_complete_docx_resume_extracts_text() -> None:
    uploaded_file = FakeUploadedFile(
        content=load_sample_resume("complete_resume.docx"),
        name="complete_resume.docx",
        mime_type=(
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        ),
    )

    result = extract_resume_text(uploaded_file)

    assert result.file_type == "docx"
    assert "Professional Summary" in result.text
    assert "Certifications" in result.text


def test_missing_skills_section_resume_is_detected() -> None:
    processed_text = process_text(
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("missing_skills_section.docx"),
                name="missing_skills_section.docx",
            )
        ).text
    )
    candidate_information = extract_candidate_information(
        processed_text.display_text
    )
    section_analysis = detect_resume_sections(
        processed_text.display_text,
        candidate_information,
    )

    assert "Skills" in section_analysis.missing_sections
    assert "Projects" in section_analysis.available_sections


def test_missing_projects_section_resume_is_detected() -> None:
    processed_text = process_text(
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("missing_projects_section.docx"),
                name="missing_projects_section.docx",
            )
        ).text
    )
    candidate_information = extract_candidate_information(
        processed_text.display_text
    )
    section_analysis = detect_resume_sections(
        processed_text.display_text,
        candidate_information,
    )

    assert "Projects" in section_analysis.missing_sections
    assert "Skills" in section_analysis.available_sections


def test_missing_email_resume_has_no_email() -> None:
    processed_text = process_text(
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("missing_email.docx"),
                name="missing_email.docx",
            )
        ).text
    )
    candidate_information = extract_candidate_information(
        processed_text.display_text
    )

    assert candidate_information.email is None
    assert candidate_information.phone is not None


def test_very_little_text_resume_is_short() -> None:
    result = extract_resume_text(
        FakeUploadedFile(
            content=load_sample_resume("very_little_text.docx"),
            name="very_little_text.docx",
        )
    )

    assert result.word_count < 20


def test_invalid_image_file_is_rejected_by_validator() -> None:
    validation_result = validate_resume_file(
        FakeUploadedFile(
            content=load_sample_resume("invalid_image.jpg"),
            name="invalid_image.jpg",
            mime_type="image/jpeg",
        )
    )

    assert validation_result.is_valid is False
    assert any(
        "Unsupported resume format" in error_message
        for error_message in validation_result.errors
    )


def test_empty_pdf_raises_extraction_error() -> None:
    with pytest.raises(
        ResumeExtractionError,
        match="No readable text was found",
    ):
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("empty.pdf"),
                name="empty.pdf",
                mime_type="application/pdf",
            )
        )


def test_several_matched_skills_resume_matches_job_requirements() -> None:
    processed_resume = process_text(
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("several_matched_skills.docx"),
                name="several_matched_skills.docx",
            )
        ).text
    )
    processed_job_description = process_text(SAMPLE_JOB_DESCRIPTION)

    resume_skills = extract_skills(processed_resume.matching_text)
    required_skills = extract_skills(
        processed_job_description.matching_text
    )
    skills_match_result = calculate_skills_match(
        resume_skills,
        required_skills,
    )

    assert skills_match_result.skills_match_score is not None
    assert skills_match_result.matched_count >= 4
    assert "python" in skills_match_result.matched_skills


def test_almost_no_matching_skills_resume_has_few_matches() -> None:
    processed_resume = process_text(
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("almost_no_matching_skills.docx"),
                name="almost_no_matching_skills.docx",
            )
        ).text
    )
    processed_job_description = process_text(SAMPLE_JOB_DESCRIPTION)

    resume_skills = extract_skills(processed_resume.matching_text)
    required_skills = extract_skills(
        processed_job_description.matching_text
    )
    skills_match_result = calculate_skills_match(
        resume_skills,
        required_skills,
    )

    assert skills_match_result.skills_match_score is not None
    assert skills_match_result.matched_count <= 1
    assert "python" in skills_match_result.missing_skills
