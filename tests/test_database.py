"""
Automated tests for SQLite analysis-report storage.
"""

from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import numpy as np
import pytest
import sqlite3
from docx import Document

from modules.analysis_pipeline import analyze_resume
from modules.database import (
    DatabaseError,
    StoredAnalysisReport,
    fetch_analysis_report_by_id,
    fetch_analysis_reports,
    initialize_database,
    save_analysis_report,
)


class FakeUploadedFile(BytesIO):
    """
    Minimal uploaded-file object for database tests.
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
    Provide deterministic embeddings for offline database tests.
    """

    def __init__(self, embeddings: np.ndarray) -> None:
        self.embeddings = embeddings

    def encode(self, texts: list[str]) -> np.ndarray:
        return self.embeddings


def create_sample_resume_docx() -> bytes:
    """
    Create an in-memory DOCX resume for database tests.
    """
    paragraphs = [
        "Ali Khan",
        "ali@example.com | +923001234567 | https://github.com/alikhan",
        "Professional Summary",
        "Python backend developer with REST API experience.",
        "Skills",
        "Python, Git, Docker, PostgreSQL, REST API, Flask",
        "Education",
        "BS Computer Science, Example University",
        "Work Experience",
        "Backend Developer Intern at Example Company. Improved performance by 30%.",
        "Projects",
        "Built a Flask REST API with PostgreSQL.",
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
    "API, PostgreSQL, and Flask experience."
)


def _create_analysis_result():
    return analyze_resume(
        FakeUploadedFile(
            content=create_sample_resume_docx(),
            name="ali_khan_resume.docx",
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


def test_database_creation(tmp_path: Path) -> None:
    database_path = tmp_path / "resume_analyzer.db"

    initialize_database(database_path)

    assert database_path.exists()


def test_table_creation(tmp_path: Path) -> None:
    database_path = tmp_path / "resume_analyzer.db"

    initialize_database(database_path)

    with sqlite3.connect(database_path) as connection:
        table_name = connection.execute(
            """
            SELECT name
            FROM sqlite_master
            WHERE type = 'table' AND name = 'analysis_reports'
            """
        ).fetchone()

    assert table_name is not None
    assert table_name[0] == "analysis_reports"


def test_save_report(tmp_path: Path) -> None:
    database_path = tmp_path / "resume_analyzer.db"
    analysis_result = _create_analysis_result()

    report_id = save_analysis_report(
        "Junior Python Developer",
        analysis_result,
        database_path=database_path,
    )

    assert isinstance(report_id, int)
    assert report_id > 0


def test_fetch_reports(tmp_path: Path) -> None:
    database_path = tmp_path / "resume_analyzer.db"
    first_result = _create_analysis_result()
    second_result = _create_analysis_result()

    first_id = save_analysis_report(
        "Junior Python Developer",
        first_result,
        database_path=database_path,
    )
    second_id = save_analysis_report(
        "Backend Engineer",
        second_result,
        database_path=database_path,
    )

    reports = fetch_analysis_reports(database_path=database_path)

    assert len(reports) == 2
    assert isinstance(reports[0], StoredAnalysisReport)
    assert reports[0].id == second_id
    assert reports[1].id == first_id


def test_fetch_report_by_id(tmp_path: Path) -> None:
    database_path = tmp_path / "resume_analyzer.db"
    analysis_result = _create_analysis_result()

    report_id = save_analysis_report(
        "Junior Python Developer",
        analysis_result,
        database_path=database_path,
    )

    report = fetch_analysis_report_by_id(
        report_id,
        database_path=database_path,
    )

    assert report is not None
    assert report.id == report_id
    assert report.job_title == "Junior Python Developer"
    assert report.resume_filename == "ali_khan_resume.docx"


def test_json_fields_deserialize_correctly(tmp_path: Path) -> None:
    database_path = tmp_path / "resume_analyzer.db"
    analysis_result = _create_analysis_result()

    report_id = save_analysis_report(
        "Junior Python Developer",
        analysis_result,
        database_path=database_path,
    )
    report = fetch_analysis_report_by_id(
        report_id,
        database_path=database_path,
    )

    assert report is not None
    assert isinstance(report.matched_skills, tuple)
    assert isinstance(report.missing_skills, tuple)
    assert isinstance(report.available_sections, tuple)
    assert isinstance(report.missing_sections, tuple)
    assert isinstance(report.ats_warnings, tuple)
    assert isinstance(report.suggestions, tuple)
    assert "python" in report.matched_skills


def test_newest_reports_returned_first(tmp_path: Path) -> None:
    database_path = tmp_path / "resume_analyzer.db"

    save_analysis_report(
        "First Role",
        _create_analysis_result(),
        database_path=database_path,
    )
    latest_id = save_analysis_report(
        "Latest Role",
        _create_analysis_result(),
        database_path=database_path,
    )

    reports = fetch_analysis_reports(database_path=database_path)

    assert reports[0].id == latest_id
    assert reports[0].job_title == "Latest Role"


def test_missing_report_id_returns_none(tmp_path: Path) -> None:
    database_path = tmp_path / "resume_analyzer.db"

    initialize_database(database_path)

    report = fetch_analysis_report_by_id(
        999,
        database_path=database_path,
    )

    assert report is None


def test_empty_job_title_is_rejected(tmp_path: Path) -> None:
    database_path = tmp_path / "resume_analyzer.db"
    analysis_result = _create_analysis_result()

    with pytest.raises(
        DatabaseError,
        match="Job title is required",
    ):
        save_analysis_report(
            "   ",
            analysis_result,
            database_path=database_path,
        )


def test_invalid_sql_failure_is_handled_clearly(
    tmp_path: Path,
) -> None:
    database_path = tmp_path / "resume_analyzer.db"

    initialize_database(database_path)

    with patch(
        "modules.database.initialize_database",
    ), patch(
        "modules.database.sqlite3.connect",
        side_effect=sqlite3.Error("simulated database failure"),
    ):
        with pytest.raises(
            DatabaseError,
            match="Could not fetch analysis reports",
        ):
            fetch_analysis_reports(database_path=database_path)
