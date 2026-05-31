"""
Automated tests for PDF and DOCX resume-text extraction.
"""

from io import BytesIO

import pytest
from docx import Document
from reportlab.pdfgen import canvas

from modules.resume_parser import (
    ResumeExtractionError,
    extract_resume_text,
)


class FakeUploadedFile(BytesIO):
    """
    Minimal uploaded-file object for automated tests.
    """

    def __init__(
        self,
        content: bytes,
        name: str,
    ) -> None:
        super().__init__(content)
        self.name = name
        self.size = len(content)


def create_pdf_bytes(
    page_texts: list[str],
) -> bytes:
    """
    Create a real in-memory PDF file for extraction tests.
    """
    output = BytesIO()
    pdf = canvas.Canvas(output)

    for page_text in page_texts:
        if page_text:
            pdf.drawString(72, 750, page_text)

        pdf.showPage()

    pdf.save()

    return output.getvalue()


def create_docx_bytes(
    paragraphs: list[str] | None = None,
    table_rows: list[list[str]] | None = None,
) -> bytes:
    """
    Create a real in-memory DOCX file for extraction tests.
    """
    output = BytesIO()
    document = Document()

    for paragraph in paragraphs or []:
        document.add_paragraph(paragraph)

    if table_rows:
        column_count = max(len(row) for row in table_rows)

        table = document.add_table(
            rows=len(table_rows),
            cols=column_count,
        )

        for row_index, row_values in enumerate(table_rows):
            for column_index, value in enumerate(row_values):
                table.cell(row_index, column_index).text = value

    document.save(output)

    return output.getvalue()


def test_missing_uploaded_file_is_rejected() -> None:
    with pytest.raises(
        ResumeExtractionError,
        match="upload a resume",
    ):
        extract_resume_text(None)


def test_unsupported_file_extension_is_rejected() -> None:
    uploaded_file = FakeUploadedFile(
        content=b"Example text",
        name="resume.txt",
    )

    with pytest.raises(
        ResumeExtractionError,
        match="Unsupported resume format",
    ):
        extract_resume_text(uploaded_file)


def test_empty_uploaded_file_is_rejected() -> None:
    uploaded_file = FakeUploadedFile(
        content=b"",
        name="resume.pdf",
    )

    with pytest.raises(
        ResumeExtractionError,
        match="empty",
    ):
        extract_resume_text(uploaded_file)


def test_pdf_text_is_extracted() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_pdf_bytes(
            ["Ali Khan Python Developer"]
        ),
        name="resume.pdf",
    )

    result = extract_resume_text(uploaded_file)

    assert result.file_type == "pdf"
    assert result.source_name == "resume.pdf"
    assert "Ali Khan" in result.text
    assert "Python Developer" in result.text
    assert result.page_count == 1
    assert result.word_count >= 4
    assert result.character_count > 0


def test_multiple_pdf_pages_are_extracted() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_pdf_bytes(
            [
                "Education Bachelor of Information Technology",
                "Skills Python Git SQL",
            ]
        ),
        name="resume.pdf",
    )

    result = extract_resume_text(uploaded_file)

    assert result.page_count == 2
    assert "Education" in result.text
    assert "Skills" in result.text
    assert "Python" in result.text


def test_pdf_without_readable_text_is_rejected() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_pdf_bytes([""]),
        name="blank_resume.pdf",
    )

    with pytest.raises(
        ResumeExtractionError,
        match="No readable text",
    ):
        extract_resume_text(uploaded_file)


def test_corrupted_pdf_is_rejected() -> None:
    uploaded_file = FakeUploadedFile(
        content=b"%PDF-1.4\nThis is not a complete PDF file.",
        name="corrupted_resume.pdf",
    )

    with pytest.raises(
        ResumeExtractionError,
        match="could not be opened",
    ):
        extract_resume_text(uploaded_file)


def test_docx_paragraph_text_is_extracted() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_docx_bytes(
            paragraphs=[
                "Sara Ahmed",
                "Junior Python Developer",
                "Skills: Python, Git, SQL",
            ]
        ),
        name="resume.docx",
    )

    result = extract_resume_text(uploaded_file)

    assert result.file_type == "docx"
    assert result.source_name == "resume.docx"
    assert "Sara Ahmed" in result.text
    assert "Python" in result.text
    assert result.paragraph_count == 3
    assert result.table_count == 0


def test_docx_table_text_is_extracted() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_docx_bytes(
            paragraphs=["Skills"],
            table_rows=[
                ["Python", "Git"],
                ["PostgreSQL", "Docker"],
            ],
        ),
        name="resume.docx",
    )

    result = extract_resume_text(uploaded_file)

    assert "Skills" in result.text
    assert "Python" in result.text
    assert "Git" in result.text
    assert "PostgreSQL" in result.text
    assert "Docker" in result.text
    assert result.table_count == 1


def test_empty_docx_is_rejected() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_docx_bytes(),
        name="empty_resume.docx",
    )

    with pytest.raises(
        ResumeExtractionError,
        match="No readable text",
    ):
        extract_resume_text(uploaded_file)


def test_corrupted_docx_is_rejected() -> None:
    uploaded_file = FakeUploadedFile(
        content=b"This is not a valid DOCX file.",
        name="corrupted_resume.docx",
    )

    with pytest.raises(
        ResumeExtractionError,
        match="could not be opened",
    ):
        extract_resume_text(uploaded_file)


def test_preview_is_shortened_when_text_is_long() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_docx_bytes(
            paragraphs=["Python Developer " * 200]
        ),
        name="resume.docx",
    )

    result = extract_resume_text(uploaded_file)
    preview = result.create_preview(max_characters=100)

    assert len(preview) < len(result.text)
    assert preview.endswith("[Preview shortened]")


def test_uploaded_file_position_is_preserved() -> None:
    uploaded_file = FakeUploadedFile(
        content=create_docx_bytes(
            paragraphs=["Position preservation test"]
        ),
        name="resume.docx",
    )

    uploaded_file.seek(5)
    original_position = uploaded_file.tell()

    extract_resume_text(uploaded_file)

    assert uploaded_file.tell() == original_position
