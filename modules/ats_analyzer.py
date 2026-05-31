"""
Calculate the Estimated ATS Compatibility Score.

Module 14 performs checklist-based ATS estimation only.
Semantic scoring, overall scoring, database storage, and PDF reports
are intentionally excluded.
"""

from __future__ import annotations

from dataclasses import dataclass
import re

from modules.candidate_extractor import CandidateInformation
from modules.score_calculator import SkillsMatchResult
from modules.section_detector import ResumeSectionAnalysis


NO_JOB_KEYWORDS_WARNING = (
    "No recognized job skills were detected in the job description, "
    "so relevant keyword points were not awarded."
)

_MIN_SUITABLE_WORD_COUNT = 250
_MAX_SUITABLE_WORD_COUNT = 1200
_MIN_READABLE_WORD_COUNT = 100
_MIN_ALPHABETIC_RATIO = 0.60

_MEASURABLE_ACHIEVEMENT_PATTERNS: tuple[re.Pattern[str], ...] = (
    re.compile(r"\d+\s*%"),
    re.compile(r"\d+\s+developers?", re.IGNORECASE),
    re.compile(r"\d+\s+projects?", re.IGNORECASE),
    re.compile(
        r"reduced\s+time\s+from\s+\d+",
        re.IGNORECASE,
    ),
    re.compile(
        r"improved\s+.+\s+by\s+\d+",
        re.IGNORECASE,
    ),
)


@dataclass(frozen=True)
class ATSCheck:
    """
    Store one ATS compatibility checklist item.
    """

    key: str
    label: str
    passed: bool
    earned_points: int
    maximum_points: int
    message: str


@dataclass(frozen=True)
class ATSAnalysis:
    """
    Store estimated ATS compatibility results.
    """

    score: int
    checks: tuple[ATSCheck, ...]
    warnings: tuple[str, ...]

    @property
    def passed_checks(self) -> tuple[ATSCheck, ...]:
        """
        Return checklist items that passed.
        """
        return tuple(
            check
            for check in self.checks
            if check.passed
        )

    @property
    def failed_checks(self) -> tuple[ATSCheck, ...]:
        """
        Return checklist items that failed.
        """
        return tuple(
            check
            for check in self.checks
            if not check.passed
        )


def _has_suitable_word_count(text: str) -> bool:
    """
    Return True when the resume length is within the suitable range.
    """
    word_count = len(text.split())

    return (
        _MIN_SUITABLE_WORD_COUNT
        <= word_count
        <= _MAX_SUITABLE_WORD_COUNT
    )


def _appears_readable(text: str) -> bool:
    """
    Return True when the resume text appears readable to an ATS.
    """
    if len(text.split()) < _MIN_READABLE_WORD_COUNT:
        return False

    non_whitespace_characters = [
        character
        for character in text
        if not character.isspace()
    ]

    if not non_whitespace_characters:
        return False

    alphabetic_count = sum(
        1
        for character in non_whitespace_characters
        if character.isalpha()
    )

    alphabetic_ratio = (
        alphabetic_count / len(non_whitespace_characters)
    )

    return alphabetic_ratio >= _MIN_ALPHABETIC_RATIO


def _has_measurable_achievement(text: str) -> bool:
    """
    Return True when at least one measurable achievement is detected.
    """
    return any(
        pattern.search(text)
        for pattern in _MEASURABLE_ACHIEVEMENT_PATTERNS
    )


def _calculate_relevant_keyword_points(
    skills_match_result: SkillsMatchResult,
) -> tuple[int, tuple[str, ...]]:
    """
    Calculate relevant keyword points and any ATS warnings.
    """
    if skills_match_result.required_count == 0:
        return (
            0,
            (NO_JOB_KEYWORDS_WARNING,),
        )

    keyword_points = round(
        (skills_match_result.skills_match_score or 0)
        / 100
        * 20
    )

    return keyword_points, ()


def calculate_estimated_ats_score(
    resume_display_text: str,
    candidate_information: CandidateInformation,
    section_analysis: ResumeSectionAnalysis,
    skills_match_result: SkillsMatchResult,
) -> ATSAnalysis:
    """
    Calculate the Estimated ATS Compatibility Score.
    """
    warnings: list[str] = []

    if skills_match_result.warning:
        warnings.append(skills_match_result.warning)

    keyword_points, keyword_warnings = (
        _calculate_relevant_keyword_points(
            skills_match_result
        )
    )

    warnings.extend(keyword_warnings)

    text_extracted = bool(resume_display_text.strip())
    email_found = bool(candidate_information.email)
    phone_found = bool(candidate_information.phone)
    skills_section_found = section_analysis.has_section("skills")
    education_section_found = section_analysis.has_section(
        "education"
    )
    experience_section_found = section_analysis.has_section(
        "work_experience"
    )
    standard_headings_used = (
        section_analysis.uses_standard_headings
    )
    suitable_word_count = _has_suitable_word_count(
        resume_display_text
    )
    readable_text = _appears_readable(resume_display_text)
    measurable_achievements = _has_measurable_achievement(
        resume_display_text
    )

    check_definitions: list[tuple[str, str, int, bool, str]] = [
        (
            "resume_text_extracted",
            "Resume text extracted successfully",
            15,
            text_extracted,
            "Readable resume text was extracted successfully.",
        ),
        (
            "email_found",
            "Email address found",
            5,
            email_found,
            "An email address was detected in the resume.",
        ),
        (
            "phone_found",
            "Phone number found",
            5,
            phone_found,
            "A phone number was detected in the resume.",
        ),
        (
            "skills_section_found",
            "Skills section found",
            10,
            skills_section_found,
            "A skills section was detected in the resume.",
        ),
        (
            "education_section_found",
            "Education section found",
            10,
            education_section_found,
            "An education section was detected in the resume.",
        ),
        (
            "experience_section_found",
            "Experience section found",
            10,
            experience_section_found,
            "A work-experience section was detected in the resume.",
        ),
        (
            "standard_headings_used",
            "Standard headings used",
            10,
            standard_headings_used,
            "Most detected section headings use standard wording.",
        ),
        (
            "relevant_job_keywords_found",
            "Relevant job keywords found",
            20,
            keyword_points > 0,
            (
                f"{keyword_points} of 20 keyword points were awarded "
                "based on recognized job requirements."
            ),
        ),
        (
            "suitable_word_count",
            "Suitable resume word count",
            5,
            suitable_word_count,
            (
                "The resume length is between "
                f"{_MIN_SUITABLE_WORD_COUNT} and "
                f"{_MAX_SUITABLE_WORD_COUNT} words."
            ),
        ),
        (
            "readable_text",
            "Resume text appears readable",
            5,
            readable_text,
            (
                "The resume contains enough readable words and "
                "alphabetic content."
            ),
        ),
        (
            "measurable_achievements_found",
            "Measurable achievements found",
            5,
            measurable_achievements,
            (
                "At least one measurable achievement was detected "
                "using numbers or percentages."
            ),
        ),
    ]

    checks: list[ATSCheck] = []

    for (
        key,
        label,
        maximum_points,
        passed,
        message,
    ) in check_definitions:
        if key == "relevant_job_keywords_found":
            earned_points = keyword_points
            passed = keyword_points > 0
        else:
            earned_points = maximum_points if passed else 0

        checks.append(
            ATSCheck(
                key=key,
                label=label,
                passed=passed,
                earned_points=earned_points,
                maximum_points=maximum_points,
                message=message,
            )
        )

    score = sum(
        check.earned_points
        for check in checks
    )
    score = max(0, min(100, score))

    return ATSAnalysis(
        score=score,
        checks=tuple(checks),
        warnings=tuple(dict.fromkeys(warnings)),
    )
