"""
Automated tests for rule-based resume-improvement suggestions.
"""

from modules.ats_analyzer import ATSAnalysis, ATSCheck
from modules.candidate_extractor import CandidateInformation
from modules.completeness_analyzer import ResumeCompletenessAnalysis
from modules.score_calculator import (
    OVERALL_MATCH_UNAVAILABLE_WARNING,
    OverallMatchResult,
    SkillsMatchResult,
)
from modules.section_detector import (
    SECTION_LABELS,
    SECTION_ORDER,
    ResumeSectionAnalysis,
)
from modules.suggestion_generator import (
    ResumeSuggestion,
    generate_resume_suggestions,
)


def _candidate(
    *,
    email: str | None = "ali@example.com",
    phone: str | None = "+923001234567",
    github_url: str | None = "https://github.com/alikhan",
    portfolio_url: str | None = "https://alikhan.dev",
) -> CandidateInformation:
    return CandidateInformation(
        name="Ali Khan",
        email=email,
        phone=phone,
        linkedin_url=None,
        github_url=github_url,
        portfolio_url=portfolio_url,
        all_emails=(email,) if email else (),
        all_phones=(phone,) if phone else (),
        all_urls=(),
    )


def _section_analysis(
    available_section_keys: tuple[str, ...],
    *,
    standard_heading_count: int = 5,
) -> ResumeSectionAnalysis:
    available_sections = tuple(
        SECTION_LABELS[section_key]
        for section_key in SECTION_ORDER
        if section_key in available_section_keys
    )
    missing_sections = tuple(
        SECTION_LABELS[section_key]
        for section_key in SECTION_ORDER
        if section_key not in available_section_keys
    )
    detected_headings = {
        section_key: SECTION_LABELS[section_key]
        for section_key in available_section_keys
        if section_key != "contact_information"
    }

    return ResumeSectionAnalysis(
        available_sections=available_sections,
        missing_sections=missing_sections,
        detected_headings=detected_headings,
        standard_heading_count=standard_heading_count,
        total_expected_sections=len(SECTION_ORDER),
    )


def _completeness_analysis(
    section_analysis: ResumeSectionAnalysis,
) -> ResumeCompletenessAnalysis:
    return ResumeCompletenessAnalysis(
        score=100,
        checks=(),
        available_sections=section_analysis.available_sections,
        missing_sections=section_analysis.missing_sections,
    )


def _skills_match_result(
    *,
    required_skills: tuple[str, ...] = ("python", "docker", "aws"),
    matched_skills: tuple[str, ...] = ("python", "docker", "aws"),
    resume_skills: tuple[str, ...] = ("python", "docker", "aws"),
    skills_match_score: float | None = 100.0,
) -> SkillsMatchResult:
    missing_skills = tuple(
        skill_name
        for skill_name in required_skills
        if skill_name not in matched_skills
    )

    return SkillsMatchResult(
        resume_skills=resume_skills,
        required_skills=required_skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        skills_match_score=skills_match_score,
    )


def _overall_match_result(
    *,
    score: float | None = 85.0,
    skills_match_score: float | None = 100.0,
    warning: str | None = None,
) -> OverallMatchResult:
    return OverallMatchResult(
        score=score,
        skills_match_score=skills_match_score,
        semantic_similarity_score=80.0,
        ats_compatibility_score=85,
        resume_completeness_score=90,
        weights={
            "skills_match": 0.40,
            "semantic_similarity": 0.30,
            "ats_compatibility": 0.20,
            "resume_completeness": 0.10,
        },
        warning=warning,
    )


def _ats_analysis(
    *,
    failed_check_keys: tuple[str, ...] = (),
    warnings: tuple[str, ...] = (),
) -> ATSAnalysis:
    checks = []

    for index, check_key in enumerate(
        (
            "resume_text_extracted",
            "email_found",
            "phone_found",
            "skills_section_found",
            "education_section_found",
            "experience_section_found",
            "standard_headings_used",
            "relevant_job_keywords_found",
            "suitable_word_count",
            "readable_text",
            "measurable_achievements_found",
        )
    ):
        passed = check_key not in failed_check_keys

        checks.append(
            ATSCheck(
                key=check_key,
                label=check_key.replace("_", " ").title(),
                passed=passed,
                earned_points=5 if passed else 0,
                maximum_points=5,
                message="Check message.",
            )
        )

    return ATSAnalysis(
        score=90,
        checks=tuple(checks),
        warnings=warnings,
    )


def _long_resume_text() -> str:
    achievement_line = (
        "Improved system performance by 30% and managed 5 developers "
        "while delivering 10 projects."
    )
    filler_words = [
        "Python",
        "development",
        "experience",
        "projects",
        "software",
        "engineering",
        "applications",
        "services",
    ]
    body_lines = [achievement_line]

    while len(" ".join(body_lines).split()) < 260:
        body_lines.append(" ".join(filler_words))

    return "\n".join(body_lines)


def _generate(
    *,
    resume_display_text: str = _long_resume_text(),
    candidate_information: CandidateInformation | None = None,
    section_analysis: ResumeSectionAnalysis | None = None,
    skills_match_result: SkillsMatchResult | None = None,
    overall_match_result: OverallMatchResult | None = None,
    ats_analysis: ATSAnalysis | None = None,
) -> object:
    section_analysis = section_analysis or _section_analysis(SECTION_ORDER)
    candidate_information = candidate_information or _candidate()
    skills_match_result = skills_match_result or _skills_match_result()
    overall_match_result = overall_match_result or _overall_match_result()
    ats_analysis = ats_analysis or _ats_analysis()

    return generate_resume_suggestions(
        resume_display_text,
        candidate_information,
        section_analysis,
        _completeness_analysis(section_analysis),
        ats_analysis,
        skills_match_result,
        overall_match_result,
    )


def test_missing_email_suggestion() -> None:
    result = _generate(
        candidate_information=_candidate(email=None),
    )

    assert any(
        "email address" in suggestion.message.lower()
        and suggestion.priority == "high"
        for suggestion in result.suggestions
    )


def test_missing_phone_suggestion() -> None:
    result = _generate(
        candidate_information=_candidate(phone=None),
    )

    assert any(
        "phone number" in suggestion.message.lower()
        and suggestion.priority == "high"
        for suggestion in result.suggestions
    )


def test_missing_projects_suggestion() -> None:
    result = _generate(
        section_analysis=_section_analysis(
            tuple(
                section_key
                for section_key in SECTION_ORDER
                if section_key != "projects"
            )
        ),
    )

    assert any(
        "Projects section" in suggestion.message
        for suggestion in result.suggestions
    )


def test_missing_summary_suggestion() -> None:
    result = _generate(
        section_analysis=_section_analysis(
            tuple(
                section_key
                for section_key in SECTION_ORDER
                if section_key != "professional_summary"
            )
        ),
    )

    assert any(
        "2-to-3-line professional summary" in suggestion.message
        for suggestion in result.suggestions
    )


def test_missing_skill_wording_is_responsible() -> None:
    result = _generate(
        skills_match_result=_skills_match_result(
            matched_skills=("python",),
            skills_match_score=33.33,
        ),
    )

    skill_suggestion = next(
        suggestion
        for suggestion in result.suggestions
        if suggestion.category == "Job Skills"
    )

    assert (
        "only if you genuinely have relevant experience"
        in skill_suggestion.message
    )
    assert "Review these job-related skills:" in skill_suggestion.message
    assert "Docker" in skill_suggestion.message or "docker" in skill_suggestion.message.lower()


def test_no_fake_skill_instruction() -> None:
    result = _generate(
        skills_match_result=_skills_match_result(
            required_skills=("docker",),
            matched_skills=(),
            resume_skills=("python",),
            skills_match_score=0.0,
        ),
    )

    for suggestion in result.suggestions:
        assert suggestion.message != "Add Docker to your resume."
        assert "Add docker to your resume." not in suggestion.message


def test_achievement_suggestion() -> None:
    result = _generate(
        ats_analysis=_ats_analysis(
            failed_check_keys=("measurable_achievements_found",),
        ),
    )

    assert any(
        "measurable achievements" in suggestion.message.lower()
        for suggestion in result.suggestions
    )


def test_github_suggestion() -> None:
    result = _generate(
        candidate_information=_candidate(github_url=None),
    )

    assert any(
        "GitHub profile link" in suggestion.message
        for suggestion in result.suggestions
    )


def test_duplicate_suggestions_are_removed() -> None:
    warning_message = (
        "Duplicate ATS warning used for testing duplicate removal."
    )
    direct_suggestion = ResumeSuggestion(
        category="Test",
        message=warning_message,
        priority="medium",
    )
    suggestions = [
        direct_suggestion,
        direct_suggestion,
    ]

    from modules.suggestion_generator import _finalize_suggestions

    result = _finalize_suggestions(suggestions)

    assert result.count == 1


def test_priority_ordering() -> None:
    from modules.suggestion_generator import _finalize_suggestions

    result = _finalize_suggestions(
        [
            ResumeSuggestion(
                category="Test",
                message="Low-priority suggestion.",
                priority="low",
            ),
            ResumeSuggestion(
                category="Test",
                message="High-priority suggestion.",
                priority="high",
            ),
            ResumeSuggestion(
                category="Test",
                message="Medium-priority suggestion.",
                priority="medium",
            ),
        ]
    )

    priorities = [
        suggestion.priority
        for suggestion in result.suggestions
    ]

    assert priorities == ["high", "medium", "low"]


def test_maximum_of_twelve_suggestions() -> None:
    result = _generate(
        candidate_information=_candidate(
            email=None,
            phone=None,
            github_url=None,
            portfolio_url=None,
        ),
        section_analysis=_section_analysis(()),
        skills_match_result=_skills_match_result(
            required_skills=(
                "python",
                "docker",
                "aws",
                "git",
                "postgresql",
            ),
            matched_skills=(),
            resume_skills=(),
            skills_match_score=0.0,
        ),
        overall_match_result=_overall_match_result(
            score=20.0,
            skills_match_score=0.0,
            warning=OVERALL_MATCH_UNAVAILABLE_WARNING,
        ),
        ats_analysis=_ats_analysis(
            failed_check_keys=(
                "measurable_achievements_found",
                "standard_headings_used",
                "suitable_word_count",
            ),
            warnings=(
                "Warning one for ATS.",
                "Warning two for ATS.",
            ),
        ),
        resume_display_text="tiny",
    )

    assert result.count <= 12


def test_no_suggestions_fallback_result() -> None:
    result = _generate()

    assert not result.has_suggestions
