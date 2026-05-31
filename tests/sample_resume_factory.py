"""
Build local sample resume files for Module 24 testing scenarios.

These files support manual checks and automated tests across parsing,
validation, section detection, and skills matching.
"""

from __future__ import annotations

from io import BytesIO
from pathlib import Path

from docx import Document
from reportlab.pdfgen import canvas

SAMPLE_RESUMES_DIR = Path(__file__).resolve().parent / "sample_resumes"

SAMPLE_JOB_DESCRIPTION = (
    "We are hiring a Python backend developer to build scalable REST APIs "
    "and services. Required skills include Python, Git, Docker, AWS, REST "
    "API, PostgreSQL, and Flask experience."
)

REQUIRED_SAMPLE_FILES: tuple[str, ...] = (
    "complete_resume.pdf",
    "complete_resume.docx",
    "missing_skills_section.docx",
    "missing_projects_section.docx",
    "missing_email.docx",
    "very_little_text.docx",
    "invalid_image.jpg",
    "empty.pdf",
    "several_matched_skills.docx",
    "almost_no_matching_skills.docx",
)


def _create_docx_bytes(paragraphs: list[str]) -> bytes:
    """
    Create an in-memory DOCX file from paragraph lines.
    """
    output = BytesIO()
    document = Document()

    for paragraph in paragraphs:
        document.add_paragraph(paragraph)

    document.save(output)

    return output.getvalue()


def _create_pdf_bytes(paragraphs: list[str]) -> bytes:
    """
    Create an in-memory PDF file from paragraph lines.
    """
    output = BytesIO()
    pdf = canvas.Canvas(output)
    y_position = 750.0

    for paragraph in paragraphs:
        cleaned_paragraph = paragraph.strip()

        if not cleaned_paragraph:
            y_position -= 16.0
            continue

        pdf.drawString(72.0, y_position, cleaned_paragraph[:100])
        y_position -= 14.0

        if y_position < 72.0:
            pdf.showPage()
            y_position = 750.0

    pdf.showPage()
    pdf.save()

    return output.getvalue()


def _create_empty_pdf_bytes() -> bytes:
    """
    Create a valid PDF file without extractable text.
    """
    output = BytesIO()
    pdf = canvas.Canvas(output)
    pdf.showPage()
    pdf.save()

    return output.getvalue()


def _create_invalid_image_bytes() -> bytes:
    """
    Create a small valid JPEG image for unsupported-format tests.
    """
    return bytes.fromhex(
        "ffd8ffe000104a46494600010100000100010000"
        "ffdb004300080606070605080707070909080a0c141d0c0b0b0c1912130f141d1a"
        "ffdb0043010909090c0b0c181d141d1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a"
        "1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a1a"
        "ffc00011080001000103011100021101031101"
        "ffc40014000100000000000000000000000000000008"
        "ffc4001410010000000000000000000000000000000000"
        "ffda000c03010002110311003f00bf8000000000000000ffd9"
    )


def _complete_resume_paragraphs() -> list[str]:
    """
    Build a complete resume with all standard sections.
    """
    paragraphs = [
        "Ali Khan",
        "ali@example.com | +923001234567 | https://github.com/alikhan",
        "Professional Summary",
        "Python backend developer with REST API and PostgreSQL experience.",
        "Skills",
        "Python, Git, Docker, PostgreSQL, REST API, Flask",
        "Education",
        "BS Computer Science, Example University",
        "Work Experience",
        (
            "Backend Developer Intern at Example Company. "
            "Improved API performance by 30%."
        ),
        "Projects",
        "Built a Flask REST API with PostgreSQL and Docker.",
        "Certifications",
        "AWS Certified Cloud Practitioner",
    ]

    filler_words = [
        "Python",
        "development",
        "software",
        "engineering",
        "applications",
        "services",
    ]

    while len(" ".join(paragraphs).split()) < 260:
        paragraphs.append(" ".join(filler_words))

    return paragraphs


def _missing_skills_section_paragraphs() -> list[str]:
    """
    Build a resume that omits the Skills section.
    """
    return [
        "Ali Khan",
        "ali@example.com | +923001234567 | https://github.com/alikhan",
        "Professional Summary",
        "Python backend developer with REST API experience.",
        "Education",
        "BS Computer Science, Example University",
        "Work Experience",
        "Backend Developer Intern at Example Company.",
        "Projects",
        "Built a Flask REST API with PostgreSQL.",
        "Certifications",
        "AWS Certified Cloud Practitioner",
    ]


def _missing_projects_section_paragraphs() -> list[str]:
    """
    Build a resume that omits the Projects section.
    """
    return [
        "Ali Khan",
        "ali@example.com | +923001234567 | https://github.com/alikhan",
        "Professional Summary",
        "Python backend developer with REST API experience.",
        "Skills",
        "Python, Git, Docker, PostgreSQL, REST API, Flask",
        "Education",
        "BS Computer Science, Example University",
        "Work Experience",
        "Backend Developer Intern at Example Company.",
        "Certifications",
        "AWS Certified Cloud Practitioner",
    ]


def _missing_email_paragraphs() -> list[str]:
    """
    Build a resume without an email address.
    """
    return [
        "Sara Ahmed",
        "+923001112233 | https://github.com/saraahmed",
        "Professional Summary",
        "Software engineering student seeking an internship.",
        "Skills",
        "Python, Git, JavaScript",
        "Education",
        "BS Computer Science, Example University",
        "Work Experience",
        "Teaching assistant for introductory programming courses.",
        "Projects",
        "Built a student attendance tracker.",
        "Certifications",
        "None",
    ]


def _very_little_text_paragraphs() -> list[str]:
    """
    Build a very short resume for low-content tests.
    """
    return [
        "John Doe",
        "Short resume.",
    ]


def _several_matched_skills_paragraphs() -> list[str]:
    """
    Build a resume that should match many required job skills.
    """
    return [
        "Ali Khan",
        "ali@example.com | +923001234567 | https://github.com/alikhan",
        "Professional Summary",
        (
            "Python backend developer experienced with Flask, REST API, "
            "PostgreSQL, Docker, Git, and AWS deployments."
        ),
        "Skills",
        "Python, Git, Docker, PostgreSQL, REST API, Flask, AWS",
        "Education",
        "BS Computer Science, Example University",
        "Work Experience",
        (
            "Backend Developer at Example Company. Built REST APIs with "
            "Flask and PostgreSQL and deployed services with Docker."
        ),
        "Projects",
        "Developed a Flask REST API backed by PostgreSQL.",
        "Certifications",
        "AWS Certified Cloud Practitioner",
    ]


def _almost_no_matching_skills_paragraphs() -> list[str]:
    """
    Build a resume that should match very few backend job skills.
    """
    return [
        "Jane Smith",
        "jane@example.com | +923009998877",
        "Professional Summary",
        "Administrative assistant with office and records experience.",
        "Skills",
        "Microsoft Word, Microsoft Excel, Data Entry, Typing, Filing",
        "Education",
        "Associate Degree in Business Administration",
        "Work Experience",
        "Office Assistant at Example Office. Managed records and schedules.",
        "Projects",
        "Organized a community filing and records project.",
        "Certifications",
        "Office Administration Certificate",
    ]


def build_sample_resume_files(
    target_dir: Path | None = None,
) -> dict[str, Path]:
    """
    Write all required sample resume files to disk.
    """
    output_dir = target_dir or SAMPLE_RESUMES_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    complete_paragraphs = _complete_resume_paragraphs()

    file_builders: dict[str, bytes] = {
        "complete_resume.pdf": _create_pdf_bytes(complete_paragraphs),
        "complete_resume.docx": _create_docx_bytes(complete_paragraphs),
        "missing_skills_section.docx": _create_docx_bytes(
            _missing_skills_section_paragraphs()
        ),
        "missing_projects_section.docx": _create_docx_bytes(
            _missing_projects_section_paragraphs()
        ),
        "missing_email.docx": _create_docx_bytes(_missing_email_paragraphs()),
        "very_little_text.docx": _create_docx_bytes(
            _very_little_text_paragraphs()
        ),
        "invalid_image.jpg": _create_invalid_image_bytes(),
        "empty.pdf": _create_empty_pdf_bytes(),
        "several_matched_skills.docx": _create_docx_bytes(
            _several_matched_skills_paragraphs()
        ),
        "almost_no_matching_skills.docx": _create_docx_bytes(
            _almost_no_matching_skills_paragraphs()
        ),
    }

    written_paths: dict[str, Path] = {}

    for filename, content in file_builders.items():
        file_path = output_dir / filename
        file_path.write_bytes(content)
        written_paths[filename] = file_path

    return written_paths


def ensure_sample_resume_files_exist(
    target_dir: Path | None = None,
) -> dict[str, Path]:
    """
    Ensure all required sample files exist, creating them when missing.
    """
    output_dir = target_dir or SAMPLE_RESUMES_DIR
    output_dir.mkdir(parents=True, exist_ok=True)

    missing_files = [
        filename
        for filename in REQUIRED_SAMPLE_FILES
        if not (output_dir / filename).exists()
    ]

    if missing_files:
        return build_sample_resume_files(output_dir)

    return {
        filename: output_dir / filename
        for filename in REQUIRED_SAMPLE_FILES
    }


def load_sample_resume(filename: str) -> bytes:
    """
    Load one sample resume file from the local sample directory.
    """
    if filename not in REQUIRED_SAMPLE_FILES:
        raise ValueError(f"Unknown sample resume file: {filename}")

    file_path = SAMPLE_RESUMES_DIR / filename

    if not file_path.exists():
        build_sample_resume_files(SAMPLE_RESUMES_DIR)

    return file_path.read_bytes()


def sample_resume_path(filename: str) -> Path:
    """
    Return the path to one sample resume file.
    """
    ensure_sample_resume_files_exist()

    return SAMPLE_RESUMES_DIR / filename
