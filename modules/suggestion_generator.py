"""
Generate rule-based resume-improvement suggestions.

Module 17 produces responsible, priority-sorted suggestions only.
Database storage and PDF reports are intentionally excluded.
"""

from __future__ import annotations

from dataclasses import dataclass

from modules.ats_analyzer import ATSAnalysis
from modules.candidate_extractor import CandidateInformation
from modules.completeness_analyzer import ResumeCompletenessAnalysis
from modules.score_calculator import (
    OVERALL_MATCH_UNAVAILABLE_WARNING,
    OverallMatchResult,
    SkillsMatchResult,
)
from modules.section_detector import ResumeSectionAnalysis


_MIN_SUITABLE_WORD_COUNT = 250
_MAX_SUITABLE_WORD_COUNT = 1200
_MAX_SUGGESTIONS = 12

_PRIORITY_ORDER = {
    "high": 0,
    "medium": 1,
    "low": 2,
}


@dataclass(frozen=True)
class ResumeSuggestion:
    """
    Store one resume-improvement suggestion.
    """

    category: str
    message: str
    priority: str


@dataclass(frozen=True)
class SuggestionsResult:
    """
    Store generated resume-improvement suggestions.
    """

    suggestions: tuple[ResumeSuggestion, ...]

    @property
    def count(self) -> int:
        """
        Return the number of suggestions.
        """
        return len(self.suggestions)

    @property
    def has_suggestions(self) -> bool:
        """
        Return True when at least one suggestion is available.
        """
        return self.count > 0


def _is_student_resume(
    section_analysis: ResumeSectionAnalysis,
) -> bool:
    """
    Return True when the resume appears to be student-focused.
    """
    return not section_analysis.has_section("work_experience")


def _is_technical_candidate(
    section_analysis: ResumeSectionAnalysis,
    skills_match_result: SkillsMatchResult,
) -> bool:
    """
    Return True when the resume appears to target a technical role.
    """
    return (
        section_analysis.has_section("skills")
        or bool(skills_match_result.resume_skills)
        or bool(skills_match_result.required_skills)
    )


def _format_skill_list(skill_names: tuple[str, ...]) -> str:
    """
    Format canonical skill names for display in a suggestion message.
    """
    formatted_names = []

    for skill_name in skill_names:
        display_name = skill_name.replace("_", " ")

        if display_name.isupper():
            formatted_names.append(display_name)
        else:
            formatted_names.append(display_name.title())

    return ", ".join(formatted_names)


def _get_failed_ats_check(
    ats_analysis: ATSAnalysis,
    check_key: str,
) -> bool:
    """
    Return True when the requested ATS check failed.
    """
    return any(
        check.key == check_key and not check.passed
        for check in ats_analysis.checks
    )


def _resume_word_count(resume_display_text: str) -> int:
    """
    Return the resume word count.
    """
    return len(resume_display_text.split())


def _finalize_suggestions(
    suggestions: list[ResumeSuggestion],
) -> SuggestionsResult:
    """
    Remove duplicates, sort by priority, and limit suggestion count.
    """
    unique_messages: set[str] = set()
    unique_suggestions: list[ResumeSuggestion] = []

    for suggestion in suggestions:
        if suggestion.message in unique_messages:
            continue

        unique_messages.add(suggestion.message)
        unique_suggestions.append(suggestion)

    unique_suggestions.sort(
        key=lambda suggestion: (
            _PRIORITY_ORDER[suggestion.priority],
            suggestion.message,
        )
    )

    return SuggestionsResult(
        suggestions=tuple(
            unique_suggestions[:_MAX_SUGGESTIONS]
        )
    )


def generate_resume_suggestions(
    resume_display_text: str,
    candidate_information: CandidateInformation,
    section_analysis: ResumeSectionAnalysis,
    completeness_analysis: ResumeCompletenessAnalysis,
    ats_analysis: ATSAnalysis,
    skills_match_result: SkillsMatchResult,
    overall_match_result: OverallMatchResult,
) -> SuggestionsResult:
    """
    Generate responsible resume-improvement suggestions from analysis results.
    """
    suggestions: list[ResumeSuggestion] = []
    is_student_resume = _is_student_resume(section_analysis)
    is_technical_candidate = _is_technical_candidate(
        section_analysis,
        skills_match_result,
    )

    if not candidate_information.email:
        suggestions.append(
            ResumeSuggestion(
                category="Contact Information",
                message=(
                    "Add a professional email address to your resume so "
                    "recruiters can contact you."
                ),
                priority="high",
            )
        )

    if not candidate_information.phone:
        suggestions.append(
            ResumeSuggestion(
                category="Contact Information",
                message=(
                    "Add a phone number to your resume so recruiters "
                    "can contact you."
                ),
                priority="high",
            )
        )

    if not section_analysis.has_section("professional_summary"):
        suggestions.append(
            ResumeSuggestion(
                category="Resume Sections",
                message=(
                    "Add a short 2-to-3-line professional summary or "
                    "objective near the top of your resume."
                ),
                priority="medium",
            )
        )

    if not section_analysis.has_section("skills"):
        suggestions.append(
            ResumeSuggestion(
                category="Resume Sections",
                message=(
                    "Add a dedicated Skills section so job-related "
                    "strengths are easy to identify."
                ),
                priority="high",
            )
        )

    if not section_analysis.has_section("education"):
        suggestions.append(
            ResumeSuggestion(
                category="Resume Sections",
                message=(
                    "Add an Education section with your degree, "
                    "institution, and relevant coursework if applicable."
                ),
                priority=(
                    "high"
                    if is_student_resume
                    else "medium"
                ),
            )
        )

    if not section_analysis.has_section("work_experience"):
        suggestions.append(
            ResumeSuggestion(
                category="Resume Sections",
                message=(
                    "Add relevant internship, freelance, volunteer, or "
                    "practical experience if available."
                ),
                priority="medium",
            )
        )

    if not section_analysis.has_section("projects"):
        suggestions.append(
            ResumeSuggestion(
                category="Resume Sections",
                message=(
                    "Add a Projects section to showcase academic, "
                    "personal, or practical work."
                ),
                priority=(
                    "high"
                    if is_student_resume
                    else "medium"
                ),
            )
        )

    if not section_analysis.has_section("certifications"):
        suggestions.append(
            ResumeSuggestion(
                category="Resume Sections",
                message=(
                    "Add only relevant certifications that support "
                    "your target role."
                ),
                priority="low",
            )
        )

    if skills_match_result.missing_skills:
        formatted_skills = _format_skill_list(
            skills_match_result.missing_skills
        )

        suggestions.append(
            ResumeSuggestion(
                category="Job Skills",
                message=(
                    f"Review these job-related skills: {formatted_skills}. "
                    "Add them only if you genuinely have relevant experience."
                ),
                priority="medium",
            )
        )

    if _get_failed_ats_check(
        ats_analysis,
        "measurable_achievements_found",
    ):
        suggestions.append(
            ResumeSuggestion(
                category="Achievements",
                message=(
                    "Add measurable achievements where possible, such as "
                    "project counts, performance improvements, or "
                    "percentages."
                ),
                priority="medium",
            )
        )

    word_count = _resume_word_count(resume_display_text)

    if word_count < _MIN_SUITABLE_WORD_COUNT:
        suggestions.append(
            ResumeSuggestion(
                category="Resume Length",
                message=(
                    "Add relevant project, education, skill, or "
                    "experience details to make the resume more complete."
                ),
                priority="medium",
            )
        )
    elif word_count > _MAX_SUITABLE_WORD_COUNT:
        suggestions.append(
            ResumeSuggestion(
                category="Resume Length",
                message=(
                    "Reduce less-relevant content and keep the resume "
                    "focused on the target role."
                ),
                priority="low",
            )
        )

    if (
        is_technical_candidate
        and not candidate_information.github_url
    ):
        suggestions.append(
            ResumeSuggestion(
                category="Online Profiles",
                message=(
                    "Add a GitHub profile link if you have relevant "
                    "technical projects to share."
                ),
                priority="medium",
            )
        )

    if not candidate_information.portfolio_url:
        suggestions.append(
            ResumeSuggestion(
                category="Online Profiles",
                message=(
                    "Add a portfolio URL if you have relevant project "
                    "work or samples to share."
                ),
                priority="low",
            )
        )

    if _get_failed_ats_check(
        ats_analysis,
        "standard_headings_used",
    ):
        suggestions.append(
            ResumeSuggestion(
                category="ATS Compatibility",
                message=(
                    "Use standard section headings such as Skills, "
                    "Education, and Work Experience."
                ),
                priority="medium",
            )
        )

    for warning_message in ats_analysis.warnings:
        suggestions.append(
            ResumeSuggestion(
                category="ATS Compatibility",
                message=warning_message,
                priority="medium",
            )
        )

    if overall_match_result.warning == OVERALL_MATCH_UNAVAILABLE_WARNING:
        suggestions.append(
            ResumeSuggestion(
                category="Overall Match",
                message=(
                    "Paste a more detailed job description that includes "
                    "recognizable required skills."
                ),
                priority="high",
            )
        )
    elif (
        overall_match_result.can_display_score
        and overall_match_result.score is not None
        and overall_match_result.score < 60
    ):
        suggestions.append(
            ResumeSuggestion(
                category="Overall Match",
                message=(
                    "Review the missing skills and resume sections above "
                    "to improve your overall match."
                ),
                priority="medium",
            )
        )

    return _finalize_suggestions(suggestions)
