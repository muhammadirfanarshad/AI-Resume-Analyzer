"""
Module 25 acceptance tests confirming each component works separately.

These tests map directly to the development-plan checklist for individual
module verification and reuse the Module 24 sample resume files.
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

import numpy as np
import pytest

from config import OVERALL_SCORE_WEIGHTS
from modules.ats_analyzer import calculate_estimated_ats_score
from modules.candidate_extractor import extract_candidate_information
from modules.completeness_analyzer import calculate_resume_completeness
from modules.database import (
    fetch_analysis_report_by_id,
    initialize_database,
    save_analysis_report,
)
from modules.file_validator import validate_resume_file
from modules.report_generator import (
    create_pdf_report_data_from_analysis,
    generate_pdf_report,
)
from modules.resume_parser import extract_resume_text
from modules.score_calculator import (
    calculate_overall_match_score,
    calculate_skills_match,
)
from modules.section_detector import detect_resume_sections
from modules.semantic_analyzer import calculate_semantic_similarity
from modules.skills_extractor import extract_skills
from modules.text_processor import process_text
from modules.analysis_pipeline import analyze_resume
from tests.sample_resume_factory import (
    SAMPLE_JOB_DESCRIPTION,
    SAMPLE_RESUMES_DIR,
    build_sample_resume_files,
    load_sample_resume,
)


INDIVIDUAL_MODULE_TEST_MATRIX: tuple[tuple[str, str], ...] = (
    ("File Validator", "Reject unsupported file types"),
    ("Resume Parser", "Extract readable PDF and DOCX text"),
    ("Candidate Extractor", "Find email and phone number"),
    ("Section Detector", "Detect present and missing sections"),
    ("Skills Extractor", "Find known skills"),
    ("Skills Matcher", "Return correct matched and missing skills"),
    ("ATS Analyzer", "Return score between 0 and 100"),
    ("Completeness Analyzer", "Return score between 0 and 100"),
    ("Semantic Analyzer", "Return AI similarity score"),
    ("Score Calculator", "Calculate correct weighted score"),
    ("Database", "Save and fetch analysis record"),
    ("Report Generator", "Create downloadable PDF"),
)


class FakeUploadedFile(BytesIO):
    """
    Minimal uploaded-file object for individual module tests.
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
    Provide deterministic embeddings for offline semantic tests.
    """

    def __init__(self, embeddings: np.ndarray) -> None:
        self.embeddings = embeddings

    def encode(self, texts: list[str]) -> np.ndarray:
        return self.embeddings


@pytest.fixture(scope="module", autouse=True)
def _ensure_sample_resume_files() -> None:
    """
    Ensure Module 24 sample files exist before individual module tests run.
    """
    build_sample_resume_files(SAMPLE_RESUMES_DIR)


def test_module_test_matrix_covers_required_components() -> None:
    module_names = {module_name for module_name, _ in INDIVIDUAL_MODULE_TEST_MATRIX}

    assert len(INDIVIDUAL_MODULE_TEST_MATRIX) == 12
    assert "File Validator" in module_names
    assert "Report Generator" in module_names


def test_file_validator_rejects_unsupported_file_types() -> None:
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


def test_resume_parser_extracts_readable_pdf_and_docx_text() -> None:
    pdf_result = extract_resume_text(
        FakeUploadedFile(
            content=load_sample_resume("complete_resume.pdf"),
            name="complete_resume.pdf",
            mime_type="application/pdf",
        )
    )
    docx_result = extract_resume_text(
        FakeUploadedFile(
            content=load_sample_resume("complete_resume.docx"),
            name="complete_resume.docx",
            mime_type=(
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
        )
    )

    assert pdf_result.file_type == "pdf"
    assert docx_result.file_type == "docx"
    assert "Ali Khan" in pdf_result.text
    assert "Professional Summary" in docx_result.text


def test_candidate_extractor_finds_email_and_phone_number() -> None:
    processed_text = process_text(
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("complete_resume.docx"),
                name="complete_resume.docx",
            )
        ).text
    )
    candidate_information = extract_candidate_information(
        processed_text.display_text
    )

    assert candidate_information.email == "ali@example.com"
    assert candidate_information.phone is not None


def test_section_detector_detects_present_and_missing_sections() -> None:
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
    assert "Education" in section_analysis.available_sections


def test_skills_extractor_finds_known_skills() -> None:
    processed_resume = process_text(
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("several_matched_skills.docx"),
                name="several_matched_skills.docx",
            )
        ).text
    )

    extracted_skills = extract_skills(processed_resume.matching_text)

    assert "python" in extracted_skills.skill_names
    assert "git" in extracted_skills.skill_names
    assert "docker" in extracted_skills.skill_names


def test_skills_matcher_returns_correct_matched_and_missing_skills() -> None:
    processed_job_description = process_text(SAMPLE_JOB_DESCRIPTION)
    required_skills = extract_skills(
        processed_job_description.matching_text
    )

    strong_match_resume = process_text(
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("several_matched_skills.docx"),
                name="several_matched_skills.docx",
            )
        ).text
    )
    strong_match_result = calculate_skills_match(
        extract_skills(strong_match_resume.matching_text),
        required_skills,
    )

    weak_match_resume = process_text(
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("almost_no_matching_skills.docx"),
                name="almost_no_matching_skills.docx",
            )
        ).text
    )
    weak_match_result = calculate_skills_match(
        extract_skills(weak_match_resume.matching_text),
        required_skills,
    )

    assert strong_match_result.skills_match_score == 100.0
    assert "python" in strong_match_result.matched_skills
    assert strong_match_result.missing_skills == ()

    assert weak_match_result.skills_match_score is not None
    assert weak_match_result.matched_count <= 1
    assert "python" in weak_match_result.missing_skills


def test_ats_analyzer_returns_score_between_zero_and_one_hundred() -> None:
    processed_text = process_text(
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("complete_resume.docx"),
                name="complete_resume.docx",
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
    resume_skills = extract_skills(processed_text.matching_text)
    required_skills = extract_skills(
        process_text(SAMPLE_JOB_DESCRIPTION).matching_text
    )
    skills_match_result = calculate_skills_match(
        resume_skills,
        required_skills,
    )

    ats_analysis = calculate_estimated_ats_score(
        processed_text.display_text,
        candidate_information,
        section_analysis,
        skills_match_result,
    )

    assert 0 <= ats_analysis.score <= 100


def test_completeness_analyzer_returns_score_between_zero_and_one_hundred() -> None:
    processed_text = process_text(
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("complete_resume.docx"),
                name="complete_resume.docx",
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

    completeness_analysis = calculate_resume_completeness(section_analysis)

    assert 0 <= completeness_analysis.score <= 100


def test_semantic_analyzer_returns_ai_similarity_score() -> None:
    processed_resume = process_text(
        extract_resume_text(
            FakeUploadedFile(
                content=load_sample_resume("complete_resume.docx"),
                name="complete_resume.docx",
            )
        ).text
    )
    processed_job_description = process_text(SAMPLE_JOB_DESCRIPTION)

    semantic_analysis = calculate_semantic_similarity(
        processed_resume.matching_text,
        processed_job_description.matching_text,
        model=FakeSemanticModel(
            np.array(
                [
                    [1.0, 0.0, 0.0],
                    [0.9, 0.1, 0.0],
                ]
            )
        ),
    )

    assert 0 <= semantic_analysis.score <= 100


def test_score_calculator_calculates_correct_weighted_score() -> None:
    overall_match_result = calculate_overall_match_score(
        skills_match_score=70,
        semantic_similarity_score=80,
        ats_compatibility_score=85,
        resume_completeness_score=90,
    )

    expected_score = round(
        70 * OVERALL_SCORE_WEIGHTS["skills_match"]
        + 80 * OVERALL_SCORE_WEIGHTS["semantic_similarity"]
        + 85 * OVERALL_SCORE_WEIGHTS["ats_compatibility"]
        + 90 * OVERALL_SCORE_WEIGHTS["resume_completeness"],
        2,
    )

    assert overall_match_result.score == expected_score
    assert overall_match_result.can_display_score


def test_database_saves_and_fetches_analysis_record(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "resume_analyzer.db"
    initialize_database(database_path)

    analysis_result = analyze_resume(
        FakeUploadedFile(
            content=load_sample_resume("complete_resume.docx"),
            name="complete_resume.docx",
        ),
        SAMPLE_JOB_DESCRIPTION,
        semantic_model=FakeSemanticModel(
            np.array(
                [
                    [1.0, 0.0, 0.0],
                    [0.9, 0.1, 0.0],
                ]
            )
        ),
    )

    report_id = save_analysis_report(
        "Junior Python Developer",
        analysis_result,
        database_path=database_path,
    )
    stored_report = fetch_analysis_report_by_id(
        report_id,
        database_path=database_path,
    )

    assert stored_report is not None
    assert stored_report.job_title == "Junior Python Developer"
    assert stored_report.resume_filename == "complete_resume.docx"
    assert stored_report.overall_score is not None


def test_report_generator_creates_downloadable_pdf() -> None:
    analysis_result = analyze_resume(
        FakeUploadedFile(
            content=load_sample_resume("complete_resume.docx"),
            name="complete_resume.docx",
        ),
        SAMPLE_JOB_DESCRIPTION,
        semantic_model=FakeSemanticModel(
            np.array(
                [
                    [1.0, 0.0, 0.0],
                    [0.9, 0.1, 0.0],
                ]
            )
        ),
    )

    report_data = create_pdf_report_data_from_analysis(
        analysis_result,
        "Junior Python Developer",
    )
    pdf_bytes = generate_pdf_report(report_data)

    assert isinstance(pdf_bytes, bytes)
    assert pdf_bytes.startswith(b"%PDF")
    assert len(pdf_bytes) > 0
