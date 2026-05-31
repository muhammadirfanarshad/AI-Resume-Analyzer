"""
Validate uploaded resume files and Resume Analysis form inputs.

Module 5 performs input validation only.
Resume text extraction and analysis are intentionally excluded.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile, ZipFile

from config import (
    MAX_JOB_DESCRIPTION_LENGTH,
    MAX_JOB_TITLE_LENGTH,
    MAX_RESUME_FILE_SIZE_BYTES,
    MAX_RESUME_FILE_SIZE_MB,
    MIN_JOB_DESCRIPTION_LENGTH,
    MIN_JOB_TITLE_LENGTH,
    RECOMMENDED_JOB_DESCRIPTION_LENGTH,
    SUPPORTED_RESUME_TYPES,
)


@dataclass
class ValidationResult:
    """
    Store validation errors and warnings.

    Errors prevent future analysis.
    Warnings inform the user but do not block valid input.
    """

    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def is_valid(self) -> bool:
        """
        Return True only when no blocking errors exist.
        """
        return not self.errors


def _read_uploaded_file_bytes(uploaded_file: object) -> bytes:
    """
    Read uploaded-file bytes while preserving the original file position.

    Streamlit UploadedFile objects provide getvalue(), but the fallback
    logic also supports file-like objects used in automated tests.
    """
    original_position: int | None = None

    if hasattr(uploaded_file, "tell"):
        try:
            original_position = uploaded_file.tell()
        except (OSError, ValueError):
            original_position = None

    try:
        if hasattr(uploaded_file, "getvalue"):
            data = uploaded_file.getvalue()
        else:
            if hasattr(uploaded_file, "seek"):
                uploaded_file.seek(0)

            if not hasattr(uploaded_file, "read"):
                return b""

            data = uploaded_file.read()
    finally:
        if original_position is not None and hasattr(uploaded_file, "seek"):
            try:
                uploaded_file.seek(original_position)
            except (OSError, ValueError):
                pass

    if not isinstance(data, (bytes, bytearray)):
        return b""

    return bytes(data)


def _get_uploaded_file_size(uploaded_file: object, file_bytes: bytes) -> int:
    """
    Return uploaded-file size.

    Streamlit UploadedFile provides a size attribute. A byte-length fallback
    is used for tests and other file-like objects.
    """
    size = getattr(uploaded_file, "size", None)

    if isinstance(size, int):
        return size

    return len(file_bytes)


def _validate_pdf_signature(file_bytes: bytes) -> bool:
    """
    Check whether the uploaded content appears to be a PDF file.

    A valid PDF header should appear near the beginning of the file.
    This is a lightweight file-type check, not PDF text extraction.
    """
    return b"%PDF" in file_bytes[:1024]


def _validate_docx_structure(file_bytes: bytes) -> bool:
    """
    Check whether uploaded content appears to be a valid DOCX container.

    DOCX files are ZIP-based containers. This validation checks only the
    minimum structure and does not extract resume text.
    """
    try:
        with ZipFile(BytesIO(file_bytes)) as archive:
            filenames = set(archive.namelist())

            required_files = {
                "[Content_Types].xml",
                "word/document.xml",
            }

            return required_files.issubset(filenames)
    except (BadZipFile, OSError):
        return False


def validate_resume_file(uploaded_file: object | None) -> ValidationResult:
    """
    Validate the uploaded resume file.

    Supported file types:
    - PDF
    - DOCX

    Checks:
    - file exists
    - file name exists
    - extension is supported
    - file is not empty
    - file does not exceed 5 MB
    - PDF header is valid
    - DOCX container structure is valid
    """
    result = ValidationResult()

    if uploaded_file is None:
        result.errors.append("Please upload a resume in PDF or DOCX format.")
        return result

    filename = str(getattr(uploaded_file, "name", "")).strip()

    if not filename:
        result.errors.append("The uploaded resume file does not have a valid file name.")
        return result

    extension = Path(filename).suffix.lower().lstrip(".")

    if extension not in SUPPORTED_RESUME_TYPES:
        result.errors.append(
            "Unsupported resume format. Please upload a PDF or DOCX file."
        )
        return result

    file_bytes = _read_uploaded_file_bytes(uploaded_file)
    file_size = _get_uploaded_file_size(uploaded_file, file_bytes)

    if file_size <= 0:
        result.errors.append(
            "The uploaded resume file is empty. Please select a valid PDF or DOCX file."
        )
        return result

    if file_size > MAX_RESUME_FILE_SIZE_BYTES:
        result.errors.append(
            f"The uploaded resume exceeds the {MAX_RESUME_FILE_SIZE_MB} MB limit."
        )
        return result

    if extension == "pdf" and not _validate_pdf_signature(file_bytes):
        result.errors.append(
            "The uploaded file does not appear to be a valid PDF document."
        )

    if extension == "docx" and not _validate_docx_structure(file_bytes):
        result.errors.append(
            "The uploaded file does not appear to be a valid DOCX document."
        )

    mime_type = str(getattr(uploaded_file, "type", "")).strip().lower()

    expected_mime_types = {
        "pdf": {
            "application/pdf",
        },
        "docx": {
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
            "application/zip",
            "application/octet-stream",
        },
    }

    if (
        mime_type
        and extension in expected_mime_types
        and mime_type not in expected_mime_types[extension]
    ):
        result.warnings.append(
            "The browser-reported file type is unusual. "
            "The document will be accepted because its file structure is valid."
        )

    return result


def validate_job_title(job_title: str) -> ValidationResult:
    """
    Validate the target job title.
    """
    result = ValidationResult()
    cleaned_title = job_title.strip()

    if not cleaned_title:
        result.errors.append("Please enter the target job title.")
        return result

    if len(cleaned_title) < MIN_JOB_TITLE_LENGTH:
        result.errors.append(
            f"The job title must contain at least {MIN_JOB_TITLE_LENGTH} characters."
        )

    if len(cleaned_title) > MAX_JOB_TITLE_LENGTH:
        result.errors.append(
            f"The job title must not exceed {MAX_JOB_TITLE_LENGTH} characters."
        )

    return result


def validate_job_description(job_description: str) -> ValidationResult:
    """
    Validate the pasted job description.
    """
    result = ValidationResult()
    cleaned_description = job_description.strip()

    if not cleaned_description:
        result.errors.append("Please paste the target job description.")
        return result

    if len(cleaned_description) < MIN_JOB_DESCRIPTION_LENGTH:
        result.errors.append(
            "The job description is too short. "
            f"Please enter at least {MIN_JOB_DESCRIPTION_LENGTH} characters."
        )
        return result

    if len(cleaned_description) > MAX_JOB_DESCRIPTION_LENGTH:
        result.errors.append(
            "The job description is too long. "
            f"Please keep it below {MAX_JOB_DESCRIPTION_LENGTH} characters."
        )
        return result

    if len(cleaned_description) < RECOMMENDED_JOB_DESCRIPTION_LENGTH:
        result.warnings.append(
            "The job description is valid but brief. "
            "Add more details for better resume matching in later analysis."
        )

    return result


def validate_analysis_inputs(
    uploaded_resume: object | None,
    job_title: str,
    job_description: str,
) -> ValidationResult:
    """
    Validate all inputs required by the Resume Analysis form.
    """
    combined_result = ValidationResult()

    validation_results = [
        validate_resume_file(uploaded_resume),
        validate_job_title(job_title),
        validate_job_description(job_description),
    ]

    for result in validation_results:
        combined_result.errors.extend(result.errors)
        combined_result.warnings.extend(result.warnings)

    return combined_result
