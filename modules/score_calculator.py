"""
Calculate resume-analysis scores.

Module 12 calculates Skills Match Score.
Module 16 adds Overall Match Score calculation.
Database storage and PDF reports are intentionally excluded.
"""

from __future__ import annotations

from dataclasses import dataclass

from config import OVERALL_SCORE_WEIGHTS, validate_overall_score_weights
from modules.skills_extractor import ExtractedSkills


NO_JOB_REQUIREMENTS_WARNING = (
    "No recognized skills were detected in the job description. "
    "A Skills Match Score cannot be calculated."
)

OVERALL_MATCH_UNAVAILABLE_WARNING = (
    "Overall Match Score could not be calculated reliably because "
    "no recognized job skills were found."
)


class ScoreCalculationError(Exception):
    """
    Raised when score calculation receives invalid numeric inputs.
    """


@dataclass(frozen=True)
class SkillsMatchResult:
    """
    Store skills-match comparison results.
    """

    resume_skills: tuple[str, ...]
    required_skills: tuple[str, ...]
    matched_skills: tuple[str, ...]
    missing_skills: tuple[str, ...]
    skills_match_score: float | None
    warning: str | None = None

    @property
    def matched_count(self) -> int:
        """
        Return the number of matched required skills.
        """
        return len(self.matched_skills)

    @property
    def missing_count(self) -> int:
        """
        Return the number of missing required skills.
        """
        return len(self.missing_skills)

    @property
    def required_count(self) -> int:
        """
        Return the number of required job skills.
        """
        return len(self.required_skills)


@dataclass(frozen=True)
class OverallMatchResult:
    """
    Store weighted overall match results.
    """

    score: float | None
    skills_match_score: float | None
    semantic_similarity_score: float
    ats_compatibility_score: int
    resume_completeness_score: int
    weights: dict[str, float]
    warning: str | None = None

    @property
    def can_display_score(self) -> bool:
        """
        Return True when a reliable overall score is available.
        """
        return self.score is not None


def _validate_individual_score(
    score: float | int,
    field_name: str,
) -> None:
    """
    Validate that an individual score is within the 0 to 100 range.
    """
    numeric_score = float(score)

    if numeric_score < 0 or numeric_score > 100:
        raise ScoreCalculationError(
            f"{field_name} must be between 0 and 100. "
            f"Received {score}."
        )


def calculate_skills_match(
    resume_skills: ExtractedSkills,
    required_job_skills: ExtractedSkills,
) -> SkillsMatchResult:
    """
    Compare extracted resume skills against required job skills.

    The score uses canonical skills only and preserves job-requirement order.
    """
    resume_skill_set = set(resume_skills.skill_names)
    required_skills = required_job_skills.skill_names

    if not required_skills:
        return SkillsMatchResult(
            resume_skills=resume_skills.skill_names,
            required_skills=(),
            matched_skills=(),
            missing_skills=(),
            skills_match_score=None,
            warning=NO_JOB_REQUIREMENTS_WARNING,
        )

    matched_skills = tuple(
        skill_name
        for skill_name in required_skills
        if skill_name in resume_skill_set
    )

    missing_skills = tuple(
        skill_name
        for skill_name in required_skills
        if skill_name not in resume_skill_set
    )

    skills_match_score = round(
        (len(matched_skills) / len(required_skills)) * 100,
        2,
    )

    return SkillsMatchResult(
        resume_skills=resume_skills.skill_names,
        required_skills=required_skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        skills_match_score=skills_match_score,
    )


def calculate_overall_match_score(
    skills_match_score: float | None,
    semantic_similarity_score: float,
    ats_compatibility_score: int,
    resume_completeness_score: int,
) -> OverallMatchResult:
    """
    Calculate the weighted Overall Match Score from component scores.
    """
    weights = dict(OVERALL_SCORE_WEIGHTS)
    validate_overall_score_weights(weights)

    _validate_individual_score(
        semantic_similarity_score,
        "AI Semantic Similarity Score",
    )
    _validate_individual_score(
        ats_compatibility_score,
        "Estimated ATS Compatibility Score",
    )
    _validate_individual_score(
        resume_completeness_score,
        "Resume Completeness Score",
    )

    if skills_match_score is None:
        return OverallMatchResult(
            score=None,
            skills_match_score=None,
            semantic_similarity_score=semantic_similarity_score,
            ats_compatibility_score=ats_compatibility_score,
            resume_completeness_score=resume_completeness_score,
            weights=weights,
            warning=OVERALL_MATCH_UNAVAILABLE_WARNING,
        )

    _validate_individual_score(
        skills_match_score,
        "Skills Match Score",
    )

    overall_score = (
        skills_match_score * weights["skills_match"]
        + semantic_similarity_score * weights["semantic_similarity"]
        + ats_compatibility_score * weights["ats_compatibility"]
        + resume_completeness_score * weights["resume_completeness"]
    )

    return OverallMatchResult(
        score=round(overall_score, 2),
        skills_match_score=skills_match_score,
        semantic_similarity_score=semantic_similarity_score,
        ats_compatibility_score=ats_compatibility_score,
        resume_completeness_score=resume_completeness_score,
        weights=weights,
    )
