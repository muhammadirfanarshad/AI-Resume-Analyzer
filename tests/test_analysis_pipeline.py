"""
Automated tests for the central resume-analysis pipeline.
"""

from io import BytesIO

import numpy as np
import pytest
from docx import Document

from modules.analysis_pipeline import ResumeAnalysisResult, analyze_resume
from modules.resume_parser import ResumeExtractionError


class FakeUploadedFile(BytesIO):
    """
    Minimal uploaded-file object for pipeline tests.
    """

    def __init__(
        self,
        content: bytes,
        name: str,
    ) -> None:
        super().__init__(content)
        self.name = name
        self.size = len(content)


class FakeSemanticModel:
    """
    Provide deterministic embeddings for offline pipeline tests.
    """

    def __init__(self, embeddings: np.ndarray) -> None:
        self.embeddings = embeddings

    def encode(self, texts: list[str]) -> np.ndarray:
        return self.embeddings


def create_sample_resume_docx() -> bytes:
    """
    Create a detailed in-memory DOCX resume for pipeline testing.
    """
    paragraphs = [
        "Ali Khan",
        "ali@example.com | +923001234567 | https://github.com/alikhan",
        "",
        "Professional Summary",
        (
            "Python backend developer with experience building REST APIs, "
            "working with databases, and collaborating in agile teams."
        ),
        "",
        "Skills",
        "Python, Git, Docker, PostgreSQL, REST API, Flask",
        "",
        "Education",
        "Bachelor of Science in Computer Science, Example University, 2024",
        "",
        "Work Experience",
        (
            "Backend Developer Intern, Example Company, 2023 to 2024. "
            "Improved API performance by 30% and delivered 5 projects."
        ),
        "",
        "Projects",
        (
            "Resume Analyzer Project: Built a Python Flask REST API with "
            "PostgreSQL and Git-based CI/CD workflow."
        ),
        "",
        "Certifications",
        "AWS Certified Cloud Practitioner",
    ]

    filler_words = [
        "Python",
        "development",
        "software",
        "engineering",
        "applications",
        "services",
        "backend",
        "database",
        "testing",
    ]

    while len(" ".join(paragraphs).split()) < 260:
        paragraphs.append(" ".join(filler_words))

    output = BytesIO()
    document = Document()

    for paragraph in paragraphs:
        document.add_paragraph(paragraph)

    document.save(output)

    return output.getvalue()


SAMPLE_JOB_DESCRIPTION = (
    "We are hiring a Python backend developer to build scalable REST APIs "
    "and services. Required skills include Python, Git, Docker, AWS, REST "
    "API, PostgreSQL, and Flask experience. Responsibilities include "
    "database design, code reviews, and deployment automation."
)


def test_pipeline_returns_all_nested_results() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_sample_resume_docx(),
        name="ali_khan_resume.docx",
    )
    semantic_model = FakeSemanticModel(
        np.array(
            [
                [1.0, 0.0, 0.0],
                [0.9, 0.1, 0.0],
            ]
        )
    )

    result = analyze_resume(
        uploaded_file,
        SAMPLE_JOB_DESCRIPTION,
        semantic_model=semantic_model,
    )

    assert isinstance(result, ResumeAnalysisResult)
    assert result.extraction_result.source_name == "ali_khan_resume.docx"
    assert result.processed_resume_text.display_text
    assert result.processed_job_description.display_text
    assert result.candidate_information.email == "ali@example.com"
    assert result.section_analysis.available_section_count >= 5
    assert result.resume_skills.count > 0
    assert result.required_job_skills.count > 0
    assert result.skills_match_result.required_count > 0
    assert result.completeness_analysis.score >= 0
    assert 0 <= result.ats_analysis.score <= 100
    assert 0 <= result.semantic_analysis.score <= 100
    assert result.suggestions_result is not None
    assert result.overall_match_result is not None


def test_pipeline_extracts_candidate_information() -> None:
    result = analyze_resume(
        FakeUploadedFile(
            content=create_sample_resume_docx(),
            name="resume.docx",
        ),
        SAMPLE_JOB_DESCRIPTION,
        semantic_model=FakeSemanticModel(
            np.array([[1.0, 0.0], [1.0, 0.0]])
        ),
    )

    assert result.candidate_information.name == "Ali Khan"
    assert result.candidate_information.phone is not None
    assert result.candidate_information.github_url is not None


def test_pipeline_finds_resume_sections() -> None:
    result = analyze_resume(
        FakeUploadedFile(
            content=create_sample_resume_docx(),
            name="resume.docx",
        ),
        SAMPLE_JOB_DESCRIPTION,
        semantic_model=FakeSemanticModel(
            np.array([[1.0, 0.0], [1.0, 0.0]])
        ),
    )

    assert result.section_analysis.has_section("skills")
    assert result.section_analysis.has_section("education")
    assert result.section_analysis.has_section("work_experience")


def test_pipeline_extracts_skills_and_match_results() -> None:
    result = analyze_resume(
        FakeUploadedFile(
            content=create_sample_resume_docx(),
            name="resume.docx",
        ),
        SAMPLE_JOB_DESCRIPTION,
        semantic_model=FakeSemanticModel(
            np.array([[1.0, 0.0], [1.0, 0.0]])
        ),
    )

    assert "python" in result.resume_skills.skill_names
    assert "python" in result.required_job_skills.skill_names
    assert "python" in result.skills_match_result.matched_skills
    assert result.skills_match_result.matched_count > 0


def test_pipeline_scores_stay_in_valid_range() -> None:
    result = analyze_resume(
        FakeUploadedFile(
            content=create_sample_resume_docx(),
            name="resume.docx",
        ),
        SAMPLE_JOB_DESCRIPTION,
        semantic_model=FakeSemanticModel(
            np.array(
                [
                    [1.0, 0.0, 0.0],
                    [0.8, 0.6, 0.0],
                ]
            )
        ),
    )

    assert result.skills_match_result.skills_match_score is not None
    assert 0 <= result.skills_match_result.skills_match_score <= 100
    assert 0 <= result.completeness_analysis.score <= 100
    assert 0 <= result.ats_analysis.score <= 100
    assert 0 <= result.semantic_analysis.score <= 100


def test_pipeline_returns_overall_score_when_job_requirements_exist() -> None:
    result = analyze_resume(
        FakeUploadedFile(
            content=create_sample_resume_docx(),
            name="resume.docx",
        ),
        SAMPLE_JOB_DESCRIPTION,
        semantic_model=FakeSemanticModel(
            np.array([[1.0, 0.0], [1.0, 0.0]])
        ),
    )

    assert result.overall_match_result.can_display_score
    assert result.overall_match_result.score is not None
    assert 0 <= result.overall_match_result.score <= 100


def test_pipeline_returns_suggestions() -> None:
    result = analyze_resume(
        FakeUploadedFile(
            content=create_sample_resume_docx(),
            name="resume.docx",
        ),
        SAMPLE_JOB_DESCRIPTION,
        semantic_model=FakeSemanticModel(
            np.array([[1.0, 0.0], [1.0, 0.0]])
        ),
    )

    assert isinstance(result.suggestions_result.count, int)


def test_pipeline_failure_is_clear_for_unreadable_file() -> None:
    uploaded_file = FakeUploadedFile(
        content=b"not-a-valid-docx",
        name="broken_resume.docx",
    )

    with pytest.raises(
        ResumeExtractionError,
        match="could not be opened",
    ):
        analyze_resume(
            uploaded_file,
            SAMPLE_JOB_DESCRIPTION,
            semantic_model=FakeSemanticModel(
                np.array([[1.0, 0.0], [1.0, 0.0]])
            ),
        )
