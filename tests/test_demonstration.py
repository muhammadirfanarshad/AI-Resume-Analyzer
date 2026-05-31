"""
Automated checks for Module 29 demonstration assets.
"""

from pathlib import Path

from modules.file_validator import validate_analysis_inputs
from tests.sample_resume_factory import build_sample_resume_files


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEMONSTRATION_GUIDE_PATH = PROJECT_ROOT / "DEMONSTRATION.md"
DEMO_JOB_DESCRIPTION_PATH = (
    PROJECT_ROOT / "demonstration" / "sample_job_description.txt"
)
RECOMMENDED_RESUME_PATH = (
    PROJECT_ROOT / "tests" / "sample_resumes" / "complete_resume.docx"
)
ALTERNATE_RESUME_PATH = (
    PROJECT_ROOT
    / "tests"
    / "sample_resumes"
    / "almost_no_matching_skills.docx"
)


class _DemoUploadedFile:
    """
    Minimal uploaded-file object for demonstration validation tests.
    """

    def __init__(self, path: Path) -> None:
        self.name = path.name
        self.type = (
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        )
        content = path.read_bytes()
        self._content = content
        self.size = len(content)

    def getvalue(self) -> bytes:
        return self._content


def test_demonstration_guide_exists() -> None:
    assert DEMONSTRATION_GUIDE_PATH.exists()

    guide_text = DEMONSTRATION_GUIDE_PATH.read_text(encoding="utf-8")

    assert "Demonstration Flow" in guide_text
    assert "Explain the Project Problem" in guide_text
    assert "Download the Report" in guide_text


def test_demo_job_description_exists_and_is_valid() -> None:
    assert DEMO_JOB_DESCRIPTION_PATH.exists()

    job_description = DEMO_JOB_DESCRIPTION_PATH.read_text(
        encoding="utf-8"
    ).strip()

    assert len(job_description) >= 120

    validation_result = validate_analysis_inputs(
        uploaded_resume=_DemoUploadedFile(RECOMMENDED_RESUME_PATH),
        job_title="Junior Python Developer",
        job_description=job_description,
    )

    assert validation_result.is_valid is True
    assert not validation_result.errors


def test_recommended_demo_resume_files_exist() -> None:
    build_sample_resume_files(PROJECT_ROOT / "tests" / "sample_resumes")

    assert RECOMMENDED_RESUME_PATH.exists()
    assert ALTERNATE_RESUME_PATH.exists()
    assert RECOMMENDED_RESUME_PATH.stat().st_size > 0
