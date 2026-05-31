"""
Store and retrieve resume-analysis reports using SQLite.

Module 19 adds local SQLite persistence.
The Previous Reports page is connected in Module 20.
PDF report generation is intentionally excluded.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

from config import DATABASE_PATH
from modules.analysis_pipeline import ResumeAnalysisResult


class DatabaseError(Exception):
    """
    Raised when database operations cannot be completed safely.
    """


_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS analysis_reports (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    candidate_name TEXT,
    resume_filename TEXT NOT NULL,
    job_title TEXT NOT NULL,
    overall_score REAL,
    ats_score REAL NOT NULL,
    skills_score REAL,
    completeness_score REAL NOT NULL,
    semantic_score REAL NOT NULL,
    matched_skills_json TEXT NOT NULL,
    missing_skills_json TEXT NOT NULL,
    available_sections_json TEXT NOT NULL,
    missing_sections_json TEXT NOT NULL,
    ats_warnings_json TEXT NOT NULL,
    suggestions_json TEXT NOT NULL,
    analysis_date TEXT NOT NULL
)
"""


@dataclass(frozen=True)
class StoredAnalysisReport:
    """
    Store one persisted analysis report record.
    """

    id: int
    candidate_name: str | None
    resume_filename: str
    job_title: str
    overall_score: float | None
    ats_score: float
    skills_score: float | None
    completeness_score: float
    semantic_score: float
    matched_skills: tuple[str, ...]
    missing_skills: tuple[str, ...]
    available_sections: tuple[str, ...]
    missing_sections: tuple[str, ...]
    ats_warnings: tuple[str, ...]
    suggestions: tuple[str, ...]
    analysis_date: str


def _ensure_data_directory(database_path: Path) -> None:
    """
    Create the parent data directory when it does not exist.
    """
    try:
        database_path.parent.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise DatabaseError(
            f"Could not create database directory '{database_path.parent}': "
            f"{error}"
        ) from error


def _serialize_string_list(values: tuple[str, ...]) -> str:
    """
    Serialize a tuple of strings to JSON for SQLite storage.
    """
    return json.dumps(list(values))


def _deserialize_string_list(
    raw_value: str | None,
    field_name: str,
) -> tuple[str, ...]:
    """
    Deserialize a JSON string list from SQLite storage.
    """
    if raw_value is None:
        return ()

    try:
        parsed_value = json.loads(raw_value)
    except json.JSONDecodeError as error:
        raise DatabaseError(
            f"Could not decode {field_name} from the database."
        ) from error

    if not isinstance(parsed_value, list):
        raise DatabaseError(
            f"Expected {field_name} to contain a JSON list."
        )

    return tuple(str(item) for item in parsed_value)


def _row_to_stored_report(row: sqlite3.Row) -> StoredAnalysisReport:
    """
    Convert a SQLite row into a StoredAnalysisReport object.
    """
    return StoredAnalysisReport(
        id=int(row["id"]),
        candidate_name=row["candidate_name"],
        resume_filename=row["resume_filename"],
        job_title=row["job_title"],
        overall_score=row["overall_score"],
        ats_score=float(row["ats_score"]),
        skills_score=row["skills_score"],
        completeness_score=float(row["completeness_score"]),
        semantic_score=float(row["semantic_score"]),
        matched_skills=_deserialize_string_list(
            row["matched_skills_json"],
            "matched skills",
        ),
        missing_skills=_deserialize_string_list(
            row["missing_skills_json"],
            "missing skills",
        ),
        available_sections=_deserialize_string_list(
            row["available_sections_json"],
            "available sections",
        ),
        missing_sections=_deserialize_string_list(
            row["missing_sections_json"],
            "missing sections",
        ),
        ats_warnings=_deserialize_string_list(
            row["ats_warnings_json"],
            "ATS warnings",
        ),
        suggestions=_deserialize_string_list(
            row["suggestions_json"],
            "suggestions",
        ),
        analysis_date=row["analysis_date"],
    )


def initialize_database(
    database_path: Path = DATABASE_PATH,
) -> None:
    """
    Create the database file and analysis_reports table when needed.
    """
    _ensure_data_directory(database_path)

    try:
        with sqlite3.connect(database_path) as connection:
            connection.execute(_CREATE_TABLE_SQL)
            connection.commit()
    except sqlite3.Error as error:
        raise DatabaseError(
            f"Could not initialize database at '{database_path}': {error}"
        ) from error


def save_analysis_report(
    job_title: str,
    analysis_result: ResumeAnalysisResult,
    database_path: Path = DATABASE_PATH,
) -> int:
    """
    Persist one successful analysis report and return the inserted report ID.
    """
    cleaned_job_title = job_title.strip()

    if not cleaned_job_title:
        raise DatabaseError("Job title is required to save an analysis report.")

    initialize_database(database_path)

    suggestion_messages = tuple(
        suggestion.message
        for suggestion in analysis_result.suggestions_result.suggestions
    )
    analysis_date = datetime.now(timezone.utc).isoformat()

    insert_sql = """
    INSERT INTO analysis_reports (
        candidate_name,
        resume_filename,
        job_title,
        overall_score,
        ats_score,
        skills_score,
        completeness_score,
        semantic_score,
        matched_skills_json,
        missing_skills_json,
        available_sections_json,
        missing_sections_json,
        ats_warnings_json,
        suggestions_json,
        analysis_date
    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    values = (
        analysis_result.candidate_information.name,
        analysis_result.extraction_result.source_name,
        cleaned_job_title,
        analysis_result.overall_match_result.score,
        float(analysis_result.ats_analysis.score),
        analysis_result.skills_match_result.skills_match_score,
        float(analysis_result.completeness_analysis.score),
        float(analysis_result.semantic_analysis.score),
        _serialize_string_list(
            analysis_result.skills_match_result.matched_skills
        ),
        _serialize_string_list(
            analysis_result.skills_match_result.missing_skills
        ),
        _serialize_string_list(
            analysis_result.completeness_analysis.available_sections
        ),
        _serialize_string_list(
            analysis_result.completeness_analysis.missing_sections
        ),
        _serialize_string_list(analysis_result.ats_analysis.warnings),
        _serialize_string_list(suggestion_messages),
        analysis_date,
    )

    try:
        with sqlite3.connect(database_path) as connection:
            cursor = connection.execute(insert_sql, values)
            connection.commit()
            report_id = cursor.lastrowid
    except sqlite3.Error as error:
        raise DatabaseError(
            f"Could not save analysis report to '{database_path}': {error}"
        ) from error

    if report_id is None:
        raise DatabaseError(
            "The analysis report was saved, but no report ID was returned."
        )

    return int(report_id)


def fetch_analysis_reports(
    database_path: Path = DATABASE_PATH,
) -> tuple[StoredAnalysisReport, ...]:
    """
    Fetch all stored analysis reports with newest records first.
    """
    initialize_database(database_path)

    try:
        with sqlite3.connect(database_path) as connection:
            connection.row_factory = sqlite3.Row
            rows = connection.execute(
                """
                SELECT *
                FROM analysis_reports
                ORDER BY id DESC
                """
            ).fetchall()
    except sqlite3.Error as error:
        raise DatabaseError(
            f"Could not fetch analysis reports from '{database_path}': {error}"
        ) from error

    return tuple(_row_to_stored_report(row) for row in rows)


def fetch_analysis_report_by_id(
    report_id: int,
    database_path: Path = DATABASE_PATH,
) -> StoredAnalysisReport | None:
    """
    Fetch one stored analysis report by ID.
    """
    initialize_database(database_path)

    try:
        with sqlite3.connect(database_path) as connection:
            connection.row_factory = sqlite3.Row
            row = connection.execute(
                """
                SELECT *
                FROM analysis_reports
                WHERE id = ?
                """,
                (report_id,),
            ).fetchone()
    except sqlite3.Error as error:
        raise DatabaseError(
            f"Could not fetch analysis report {report_id} from "
            f"'{database_path}': {error}"
        ) from error

    if row is None:
        return None

    return _row_to_stored_report(row)
