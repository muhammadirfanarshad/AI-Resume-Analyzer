"""
Shared configuration values for the AI-Based Resume Analyzer.
"""

from pathlib import Path

APP_TITLE = "AI-Based Resume Analyzer"
APP_SUBTITLE = "ATS Scoring and Job-Matching Recommendations"

PAGE_TITLE = "AI Resume Analyzer"
PAGE_ICON = "📄"
LAYOUT = "wide"

SUPPORTED_RESUME_TYPES = ["pdf", "docx"]

NAVIGATION_OPTIONS = [
    "Home",
    "Analyze Resume",
    "Previous Reports",
    "About Project",
]

ATS_DISCLAIMER = (
    "The ATS score is an estimated compatibility score. "
    "Different companies may use different ATS rules."
)

AI_DISCLAIMER = (
    "The AI analysis provides guidance only. "
    "It should not be used as an automatic hiring or rejection decision."
)

SKILLS_RESPONSIBILITY_NOTE = (
    "Only add missing skills to your resume if you genuinely have "
    "experience with them."
)

PRIVACY_NOTE = (
    "Resume data will be processed locally and will not be sent "
    "to a paid external AI service."
)

LOCAL_AI_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"

OVERALL_SCORE_WEIGHTS = {
    "skills_match": 0.40,
    "semantic_similarity": 0.30,
    "ats_compatibility": 0.20,
    "resume_completeness": 0.10,
}


def validate_overall_score_weights(
    weights: dict[str, float] | None = None,
) -> None:
    """
    Ensure overall score weights total exactly 1.0.
    """
    active_weights = (
        weights
        if weights is not None
        else OVERALL_SCORE_WEIGHTS
    )
    total_weight = sum(active_weights.values())

    if not abs(total_weight - 1.0) < 1e-9:
        raise ValueError(
            "OVERALL_SCORE_WEIGHTS must total 1.0. "
            f"Received {total_weight}."
        )


validate_overall_score_weights()

DATA_DIRECTORY = Path("data")
DATABASE_PATH = DATA_DIRECTORY / "resume_analyzer.db"

# Resume upload validation
MAX_RESUME_FILE_SIZE_MB = 5
MAX_RESUME_FILE_SIZE_BYTES = MAX_RESUME_FILE_SIZE_MB * 1024 * 1024

# Text-input validation
MIN_JOB_TITLE_LENGTH = 2
MAX_JOB_TITLE_LENGTH = 100

MIN_JOB_DESCRIPTION_LENGTH = 50
RECOMMENDED_JOB_DESCRIPTION_LENGTH = 120
MAX_JOB_DESCRIPTION_LENGTH = 20000
