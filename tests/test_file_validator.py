"""
Automated tests for Resume Analysis input validation.
"""

from io import BytesIO
from zipfile import ZipFile

from modules.file_validator import (
    validate_analysis_inputs,
    validate_job_description,
    validate_job_title,
    validate_resume_file,
)


class FakeUploadedFile(BytesIO):
    """
    Minimal uploaded-file object for automated tests.
    """

    def __init__(
        self,
        content: bytes,
        name: str,
        mime_type: str,
        size_override: int | None = None,
    ) -> None:
        super().__init__(content)
        self.name = name
        self.type = mime_type
        self.size = len(content) if size_override is None else size_override


def create_valid_pdf_bytes() -> bytes:
    """
    Return lightweight PDF-like bytes for signature validation.
    """
    return b"%PDF-1.4\n% Test PDF content\n%%EOF"


def create_valid_docx_bytes() -> bytes:
    """
    Return a minimal DOCX-like ZIP container for structure validation.
    """
    output = BytesIO()

    with ZipFile(output, "w") as archive:
        archive.writestr(
            "[Content_Types].xml",
            "<?xml version='1.0' encoding='UTF-8'?>",
        )
        archive.writestr(
            "word/document.xml",
            "<w:document xmlns:w='http://schemas.openxmlformats.org/"
            "wordprocessingml/2006/main'></w:document>",
        )

    return output.getvalue()


def test_resume_is_required() -> None:
    result = validate_resume_file(None)

    assert not result.is_valid
    assert "Please upload a resume" in result.errors[0]


def test_unsupported_file_extension_is_rejected() -> None:
    uploaded_file = FakeUploadedFile(
        content=b"example",
        name="resume.txt",
        mime_type="text/plain",
    )

    result = validate_resume_file(uploaded_file)

    assert not result.is_valid
    assert "Unsupported resume format" in result.errors[0]


def test_empty_pdf_is_rejected() -> None:
    uploaded_file = FakeUploadedFile(
        content=b"",
        name="resume.pdf",
        mime_type="application/pdf",
    )

    result = validate_resume_file(uploaded_file)

    assert not result.is_valid
    assert "empty" in result.errors[0].lower()


def test_file_larger_than_five_mb_is_rejected() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_valid_pdf_bytes(),
        name="resume.pdf",
        mime_type="application/pdf",
        size_override=(5 * 1024 * 1024) + 1,
    )

    result = validate_resume_file(uploaded_file)

    assert not result.is_valid
    assert "5 MB limit" in result.errors[0]


def test_fake_pdf_extension_is_rejected() -> None:
    uploaded_file = FakeUploadedFile(
        content=b"This is not a PDF file.",
        name="resume.pdf",
        mime_type="application/pdf",
    )

    result = validate_resume_file(uploaded_file)

    assert not result.is_valid
    assert "valid PDF" in result.errors[0]


def test_valid_pdf_is_accepted() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_valid_pdf_bytes(),
        name="resume.pdf",
        mime_type="application/pdf",
    )

    result = validate_resume_file(uploaded_file)

    assert result.is_valid
    assert result.errors == []


def test_fake_docx_extension_is_rejected() -> None:
    uploaded_file = FakeUploadedFile(
        content=b"This is not a DOCX file.",
        name="resume.docx",
        mime_type=(
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        ),
    )

    result = validate_resume_file(uploaded_file)

    assert not result.is_valid
    assert "valid DOCX" in result.errors[0]


def test_valid_docx_is_accepted() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_valid_docx_bytes(),
        name="resume.docx",
        mime_type=(
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        ),
    )

    result = validate_resume_file(uploaded_file)

    assert result.is_valid
    assert result.errors == []


def test_unusual_mime_type_produces_warning_for_valid_pdf() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_valid_pdf_bytes(),
        name="resume.pdf",
        mime_type="application/octet-stream",
    )

    result = validate_resume_file(uploaded_file)

    assert result.is_valid
    assert len(result.warnings) == 1
    assert "unusual" in result.warnings[0].lower()


def test_job_title_is_required() -> None:
    result = validate_job_title("")

    assert not result.is_valid
    assert "target job title" in result.errors[0].lower()


def test_one_character_job_title_is_rejected() -> None:
    result = validate_job_title("A")

    assert not result.is_valid
    assert "at least 2 characters" in result.errors[0]


def test_normal_job_title_is_accepted() -> None:
    result = validate_job_title("Junior Python Developer")

    assert result.is_valid


def test_empty_job_description_is_rejected() -> None:
    result = validate_job_description("")

    assert not result.is_valid
    assert "job description" in result.errors[0].lower()


def test_short_job_description_is_rejected() -> None:
    result = validate_job_description("Python developer required.")

    assert not result.is_valid
    assert "too short" in result.errors[0].lower()


def test_brief_but_valid_job_description_produces_warning() -> None:
    description = (
        "We need a Python developer with Git knowledge and basic API experience."
    )

    result = validate_job_description(description)

    assert result.is_valid
    assert len(result.warnings) == 1


def test_detailed_job_description_is_accepted_without_warning() -> None:
    description = (
        "We are looking for a junior Python developer with experience in "
        "Python, Git, SQL, REST APIs, debugging, teamwork, and clear written "
        "communication. The candidate will assist with backend development."
    )

    result = validate_job_description(description)

    assert result.is_valid
    assert result.warnings == []


def test_all_valid_analysis_inputs_are_accepted() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_valid_pdf_bytes(),
        name="resume.pdf",
        mime_type="application/pdf",
    )

    result = validate_analysis_inputs(
        uploaded_resume=uploaded_file,
        job_title="Junior Python Developer",
        job_description=(
            "We are looking for a junior Python developer with experience "
            "in Git, SQL, APIs, problem solving, debugging, and teamwork. "
            "The candidate will assist with backend development tasks."
        ),
    )

    assert result.is_valid
    assert result.errors == []


def test_multiple_invalid_inputs_return_multiple_errors() -> None:
    result = validate_analysis_inputs(
        uploaded_resume=None,
        job_title="",
        job_description="",
    )

    assert not result.is_valid
    assert len(result.errors) == 3
