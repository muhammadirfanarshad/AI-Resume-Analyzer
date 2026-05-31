"""
Extract readable text from PDF and DOCX resumes.

Module 6 performs text extraction only.
Advanced text cleaning, candidate-detail extraction, section detection,
skills matching, scoring, and AI analysis are intentionally excluded.
"""

from __future__ import annotations

from dataclasses import dataclass
from io import BytesIO
from pathlib import Path
from zipfile import BadZipFile

from docx import Document as DocxDocument
from docx.opc.exceptions import PackageNotFoundError
from pypdf import PdfReader
from pypdf.errors import PdfReadError


class ResumeExtractionError(Exception):
    """
    Raised when readable resume text cannot be extracted safely.
    """


@dataclass(frozen=True)
class ResumeExtractionResult:
    """
    Store extracted resume text and basic extraction metadata.
    """

    text: str
    source_name: str
    file_type: str
    page_count: int | None = None
    paragraph_count: int | None = None
    table_count: int | None = None

    @property
    def character_count(self) -> int:
        """
        Return the number of extracted characters.
        """
        return len(self.text)

    @property
    def word_count(self) -> int:
        """
        Return an approximate extracted-word count.
        """
        return len(self.text.split())

    def create_preview(self, max_characters: int = 1500) -> str:
        """
        Return a shortened preview for the Streamlit interface.
        """
        if max_characters <= 0:
            return ""

        if len(self.text) <= max_characters:
            return self.text

        return f"{self.text[:max_characters].rstrip()}\n\n[Preview shortened]"


def _read_uploaded_file_bytes(uploaded_file: object) -> bytes:
    """
    Read bytes from an uploaded file while preserving its original position.

    Streamlit UploadedFile objects support getvalue(). The fallback logic
    also supports regular file-like objects used by automated tests.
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
                raise ResumeExtractionError(
                    "The uploaded resume could not be read."
                )

            data = uploaded_file.read()
    finally:
        if original_position is not None and hasattr(uploaded_file, "seek"):
            try:
                uploaded_file.seek(original_position)
            except (OSError, ValueError):
                pass

    if not isinstance(data, (bytes, bytearray)):
        raise ResumeExtractionError(
            "The uploaded resume did not provide readable file data."
        )

    file_bytes = bytes(data)

    if not file_bytes:
        raise ResumeExtractionError(
            "The uploaded resume file is empty."
        )

    return file_bytes


def _join_non_empty_blocks(text_blocks: list[str]) -> str:
    """
    Join extracted blocks while removing empty blocks only.

    Advanced normalization is intentionally deferred to Module 7.
    """
    readable_blocks = [
        block.strip()
        for block in text_blocks
        if block and block.strip()
    ]

    return "\n\n".join(readable_blocks).strip()


def _extract_pdf_text(
    file_bytes: bytes,
    source_name: str,
) -> ResumeExtractionResult:
    """
    Extract selectable text from a PDF resume.
    """
    try:
        reader = PdfReader(BytesIO(file_bytes))
    except (PdfReadError, OSError, ValueError) as error:
        raise ResumeExtractionError(
            "The PDF resume could not be opened. "
            "Please upload a valid, non-corrupted PDF file."
        ) from error

    if reader.is_encrypted:
        try:
            decrypt_result = reader.decrypt("")
        except Exception as error:
            raise ResumeExtractionError(
                "Password-protected PDF files are not supported. "
                "Please upload an unlocked resume."
            ) from error

        if decrypt_result == 0:
            raise ResumeExtractionError(
                "Password-protected PDF files are not supported. "
                "Please upload an unlocked resume."
            )

    page_text_blocks: list[str] = []

    try:
        for page_number, page in enumerate(reader.pages, start=1):
            try:
                extracted_text = page.extract_text() or ""
            except Exception as error:
                raise ResumeExtractionError(
                    f"Text could not be extracted from PDF page {page_number}."
                ) from error

            page_text_blocks.append(extracted_text)
    except ResumeExtractionError:
        raise
    except Exception as error:
        raise ResumeExtractionError(
            "The PDF resume could not be processed completely."
        ) from error

    combined_text = _join_non_empty_blocks(page_text_blocks)

    if not combined_text:
        raise ResumeExtractionError(
            "No readable text was found in the PDF resume. "
            "The file may be empty or may contain scanned images only. "
            "Please upload a PDF with selectable text."
        )

    return ResumeExtractionResult(
        text=combined_text,
        source_name=source_name,
        file_type="pdf",
        page_count=len(reader.pages),
    )


def _extract_docx_table_text(document: object) -> list[str]:
    """
    Extract readable text from DOCX tables.

    Some resumes store contact information, skills, or experience in tables.
    This method keeps basic table text without attempting complex layout
    reconstruction.
    """
    table_blocks: list[str] = []

    for table in document.tables:
        for row in table.rows:
            row_values: list[str] = []

            for cell in row.cells:
                cell_text = "\n".join(
                    paragraph.text.strip()
                    for paragraph in cell.paragraphs
                    if paragraph.text.strip()
                ).strip()

                if cell_text and cell_text not in row_values:
                    row_values.append(cell_text)

            if row_values:
                table_blocks.append(" | ".join(row_values))

    return table_blocks


def _extract_docx_text(
    file_bytes: bytes,
    source_name: str,
) -> ResumeExtractionResult:
    """
    Extract readable paragraphs and table text from a DOCX resume.
    """
    try:
        document = DocxDocument(BytesIO(file_bytes))
    except (
        PackageNotFoundError,
        BadZipFile,
        KeyError,
        OSError,
        ValueError,
    ) as error:
        raise ResumeExtractionError(
            "The DOCX resume could not be opened. "
            "Please upload a valid, non-corrupted DOCX file."
        ) from error
    except Exception as error:
        raise ResumeExtractionError(
            "The DOCX resume could not be processed."
        ) from error

    paragraph_blocks = [
        paragraph.text
        for paragraph in document.paragraphs
    ]

    table_blocks = _extract_docx_table_text(document)

    combined_text = _join_non_empty_blocks(
        paragraph_blocks + table_blocks
    )

    if not combined_text:
        raise ResumeExtractionError(
            "No readable text was found in the DOCX resume. "
            "Please upload a document containing resume text."
        )

    return ResumeExtractionResult(
        text=combined_text,
        source_name=source_name,
        file_type="docx",
        paragraph_count=len(document.paragraphs),
        table_count=len(document.tables),
    )


def extract_resume_text(
    uploaded_file: object | None,
) -> ResumeExtractionResult:
    """
    Extract readable text from an uploaded PDF or DOCX resume.

    The file should already pass Module 5 input validation. Defensive checks
    remain here so this module is safe when called independently.
    """
    if uploaded_file is None:
        raise ResumeExtractionError(
            "Please upload a resume before extracting text."
        )

    source_name = str(
        getattr(uploaded_file, "name", "")
    ).strip()

    if not source_name:
        raise ResumeExtractionError(
            "The uploaded resume file does not have a valid file name."
        )

    extension = Path(source_name).suffix.lower().lstrip(".")
    file_bytes = _read_uploaded_file_bytes(uploaded_file)

    if extension == "pdf":
        return _extract_pdf_text(
            file_bytes=file_bytes,
            source_name=source_name,
        )

    if extension == "docx":
        return _extract_docx_text(
            file_bytes=file_bytes,
            source_name=source_name,
        )

    raise ResumeExtractionError(
        "Unsupported resume format. Please upload a PDF or DOCX file."
    )
