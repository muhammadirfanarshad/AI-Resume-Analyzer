"""
Automated tests for Estimated ATS Compatibility Score calculation.
"""

from modules.ats_analyzer import (
    NO_JOB_KEYWORDS_WARNING,
    calculate_estimated_ats_score,
)
from modules.candidate_extractor import CandidateInformation
from modules.score_calculator import SkillsMatchResult
from modules.section_detector import (
    SECTION_LABELS,
    SECTION_ORDER,
    ResumeSectionAnalysis,
)


def _candidate(
    *,
    email: str | None = "ali@example.com",
    phone: str | None = "+923001234567",
) -> CandidateInformation:
    return CandidateInformation(
        name="Ali Khan",
        email=email,
        phone=phone,
        linkedin_url=None,
        github_url=None,
        portfolio_url=None,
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


def _skills_match_result(
    *,
    required_skills: tuple[str, ...] = ("python", "git", "docker", "aws"),
    matched_skills: tuple[str, ...] = ("python", "git", "docker", "aws"),
    skills_match_score: float | None = 100.0,
    warning: str | None = None,
) -> SkillsMatchResult:
    missing_skills = tuple(
        skill_name
        for skill_name in required_skills
        if skill_name not in matched_skills
    )

    return SkillsMatchResult(
        resume_skills=matched_skills,
        required_skills=required_skills,
        matched_skills=matched_skills,
        missing_skills=missing_skills,
        skills_match_score=skills_match_score,
        warning=warning,
    )


def _long_resume_text(
    *,
    include_achievement: bool = True,
    readable: bool = True,
) -> str:
    achievement_line = (
        "Improved system performance by 30% and managed a team of "
        "5 developers while delivering 10 projects."
    )

    if not include_achievement:
        achievement_line = (
            "Built backend services and collaborated with cross-functional "
            "teams on product delivery."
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

    if readable:
        return "\n".join(body_lines)

    return "@@@ ### $$$ " * 120


def test_strong_resume_returns_high_score() -> None:
    result = calculate_estimated_ats_score(
        resume_display_text=_long_resume_text(),
        candidate_information=_candidate(),
        section_analysis=_section_analysis(
            SECTION_ORDER,
            standard_heading_count=5,
        ),
        skills_match_result=_skills_match_result(),
    )

    assert result.score == 100
    assert len(result.failed_checks) == 0


def test_missing_email_loses_five_points() -> None:
    result = calculate_estimated_ats_score(
        resume_display_text=_long_resume_text(),
        candidate_information=_candidate(email=None),
        section_analysis=_section_analysis(
            SECTION_ORDER,
            standard_heading_count=5,
        ),
        skills_match_result=_skills_match_result(),
    )

    email_check = next(
        check
        for check in result.checks
        if check.key == "email_found"
    )

    assert not email_check.passed
    assert email_check.earned_points == 0
    assert result.score == 95


def test_missing_phone_loses_five_points() -> None:
    result = calculate_estimated_ats_score(
        resume_display_text=_long_resume_text(),
        candidate_information=_candidate(phone=None),
        section_analysis=_section_analysis(
            SECTION_ORDER,
            standard_heading_count=5,
        ),
        skills_match_result=_skills_match_result(),
    )

    phone_check = next(
        check
        for check in result.checks
        if check.key == "phone_found"
    )

    assert not phone_check.passed
    assert phone_check.earned_points == 0
    assert result.score == 95


def test_missing_standard_headings_loses_ten_points() -> None:
    result = calculate_estimated_ats_score(
        resume_display_text=_long_resume_text(),
        candidate_information=_candidate(),
        section_analysis=_section_analysis(
            SECTION_ORDER,
            standard_heading_count=2,
        ),
        skills_match_result=_skills_match_result(),
    )

    headings_check = next(
        check
        for check in result.checks
        if check.key == "standard_headings_used"
    )

    assert not headings_check.passed
    assert headings_check.earned_points == 0
    assert result.score == 90


def test_keyword_points_are_proportional_to_skill_score() -> None:
    result = calculate_estimated_ats_score(
        resume_display_text=_long_resume_text(),
        candidate_information=_candidate(),
        section_analysis=_section_analysis(
            (
                "contact_information",
                "skills",
                "education",
                "work_experience",
            ),
            standard_heading_count=4,
        ),
        skills_match_result=_skills_match_result(
            required_skills=("python", "git", "docker", "aws"),
            matched_skills=("python", "git"),
            skills_match_score=50.0,
        ),
    )

    keyword_check = next(
        check
        for check in result.checks
        if check.key == "relevant_job_keywords_found"
    )

    assert keyword_check.earned_points == 10
    assert keyword_check.passed


def test_no_job_skills_gives_warning_and_zero_keyword_points() -> None:
    result = calculate_estimated_ats_score(
        resume_display_text=_long_resume_text(),
        candidate_information=_candidate(),
        section_analysis=_section_analysis(
            (
                "contact_information",
                "skills",
                "education",
                "work_experience",
            ),
            standard_heading_count=4,
        ),
        skills_match_result=_skills_match_result(
            required_skills=(),
            matched_skills=(),
            skills_match_score=None,
            warning=(
                "No recognized skills were detected in the job description. "
                "A Skills Match Score cannot be calculated."
            ),
        ),
    )

    keyword_check = next(
        check
        for check in result.checks
        if check.key == "relevant_job_keywords_found"
    )

    assert keyword_check.earned_points == 0
    assert not keyword_check.passed
    assert NO_JOB_KEYWORDS_WARNING in result.warnings


def test_suitable_word_count_passes_for_long_resume() -> None:
    result = calculate_estimated_ats_score(
        resume_display_text=_long_resume_text(),
        candidate_information=_candidate(),
        section_analysis=_section_analysis(
            ("contact_information", "skills")
        ),
        skills_match_result=_skills_match_result(
            required_skills=("python",),
            matched_skills=("python",),
            skills_match_score=100.0,
        ),
    )

    word_count_check = next(
        check
        for check in result.checks
        if check.key == "suitable_word_count"
    )

    assert word_count_check.passed


def test_too_short_resume_fails_word_count_check() -> None:
    result = calculate_estimated_ats_score(
        resume_display_text="Short resume with only a few words.",
        candidate_information=_candidate(),
        section_analysis=_section_analysis(
            ("contact_information", "skills")
        ),
        skills_match_result=_skills_match_result(
            required_skills=("python",),
            matched_skills=("python",),
            skills_match_score=100.0,
        ),
    )

    word_count_check = next(
        check
        for check in result.checks
        if check.key == "suitable_word_count"
    )

    assert not word_count_check.passed


def test_unreadable_symbol_heavy_resume_fails_readability_check() -> None:
    result = calculate_estimated_ats_score(
        resume_display_text=_long_resume_text(readable=False),
        candidate_information=_candidate(),
        section_analysis=_section_analysis(
            ("contact_information", "skills")
        ),
        skills_match_result=_skills_match_result(
            required_skills=("python",),
            matched_skills=("python",),
            skills_match_score=100.0,
        ),
    )

    readability_check = next(
        check
        for check in result.checks
        if check.key == "readable_text"
    )

    assert not readability_check.passed


def test_measurable_achievements_are_detected() -> None:
    result = calculate_estimated_ats_score(
        resume_display_text=_long_resume_text(
            include_achievement=True
        ),
        candidate_information=_candidate(),
        section_analysis=_section_analysis(
            ("contact_information", "skills")
        ),
        skills_match_result=_skills_match_result(
            required_skills=("python",),
            matched_skills=("python",),
            skills_match_score=100.0,
        ),
    )

    achievement_check = next(
        check
        for check in result.checks
        if check.key == "measurable_achievements_found"
    )

    assert achievement_check.passed


def test_no_achievements_loses_five_points() -> None:
    result = calculate_estimated_ats_score(
        resume_display_text=_long_resume_text(
            include_achievement=False
        ),
        candidate_information=_candidate(),
        section_analysis=_section_analysis(
            SECTION_ORDER,
            standard_heading_count=5,
        ),
        skills_match_result=_skills_match_result(),
    )

    achievement_check = next(
        check
        for check in result.checks
        if check.key == "measurable_achievements_found"
    )

    assert not achievement_check.passed
    assert achievement_check.earned_points == 0


def test_score_always_stays_within_valid_range() -> None:
    result = calculate_estimated_ats_score(
        resume_display_text="tiny",
        candidate_information=_candidate(
            email=None,
            phone=None,
        ),
        section_analysis=_section_analysis(()),
        skills_match_result=_skills_match_result(
            required_skills=(),
            matched_skills=(),
            skills_match_score=None,
            warning="No recognized skills were detected.",
        ),
    )

    assert isinstance(result.score, int)
    assert 0 <= result.score <= 100
