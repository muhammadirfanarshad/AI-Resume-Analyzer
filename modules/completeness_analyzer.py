"""
Calculate Resume Completeness Score from detected resume sections.

Module 13 performs section-weighted completeness scoring only.
ATS scoring, semantic scoring, overall scoring, database storage, and
PDF reports are intentionally excluded.
"""

from __future__ import annotations

from dataclasses import dataclass

from modules.section_detector import (
    SECTION_LABELS,
    SECTION_ORDER,
    ResumeSectionAnalysis,
)


COMPLETENESS_WEIGHTS: dict[str, int] = {
    "contact_information": 15,
    "professional_summary": 10,
    "skills": 20,
    "education": 15,
    "work_experience": 20,
    "projects": 15,
    "certifications": 5,
}


@dataclass(frozen=True)
class CompletenessCheck:
    """
    Store one resume-section completeness check.
    """

    section_key: str
    section_label: str
    available: bool
    earned_points: int
    maximum_points: int


@dataclass(frozen=True)
class ResumeCompletenessAnalysis:
    """
    Store resume completeness score and detailed section checks.
    """

    score: int
    checks: tuple[CompletenessCheck, ...]
    available_sections: tuple[str, ...]
    missing_sections: tuple[str, ...]


def calculate_resume_completeness(
    section_analysis: ResumeSectionAnalysis,
) -> ResumeCompletenessAnalysis:
    """
    Calculate Resume Completeness Score from section-detection results.
    """
    checks: list[CompletenessCheck] = []
    total_score = 0

    for section_key in SECTION_ORDER:
        maximum_points = COMPLETENESS_WEIGHTS[section_key]
        section_label = SECTION_LABELS[section_key]
        available = section_analysis.has_section(section_key)
        earned_points = maximum_points if available else 0

        total_score += earned_points

        checks.append(
            CompletenessCheck(
                section_key=section_key,
                section_label=section_label,
                available=available,
                earned_points=earned_points,
                maximum_points=maximum_points,
            )
        )

    score = max(0, min(100, total_score))

    return ResumeCompletenessAnalysis(
        score=score,
        checks=tuple(checks),
        available_sections=section_analysis.available_sections,
        missing_sections=section_analysis.missing_sections,
    )
