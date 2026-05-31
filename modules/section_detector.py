"""
Detect available and missing resume sections from cleaned display text.

Module 9 performs conservative section-heading detection only.
Skills extraction, scoring, database storage, PDF reports, and AI analysis
are intentionally excluded.
"""

from __future__ import annotations

from dataclasses import dataclass

from modules.candidate_extractor import CandidateInformation


class SectionDetectionError(Exception):
    """
    Raised when resume-section detection cannot be processed safely.
    """


SECTION_LABELS: dict[str, str] = {
    "contact_information": "Contact Information",
    "professional_summary": "Professional Summary or Objective",
    "skills": "Skills",
    "education": "Education",
    "work_experience": "Work Experience",
    "projects": "Projects",
    "certifications": "Certifications",
}

SECTION_ORDER: tuple[str, ...] = tuple(SECTION_LABELS.keys())

SECTION_ALIASES: dict[str, tuple[str, ...]] = {
    "professional_summary": (
        "summary",
        "professional summary",
        "profile",
        "professional profile",
        "objective",
        "career objective",
        "about me",
    ),
    "skills": (
        "skills",
        "technical skills",
        "core skills",
        "core competencies",
        "competencies",
        "technologies",
    ),
    "education": (
        "education",
        "academic background",
        "academic qualifications",
        "qualifications",
    ),
    "work_experience": (
        "experience",
        "work experience",
        "professional experience",
        "employment history",
        "work history",
    ),
    "projects": (
        "projects",
        "academic projects",
        "personal projects",
        "selected projects",
    ),
    "certifications": (
        "certifications",
        "certificates",
        "licenses and certifications",
        "courses and certifications",
    ),
}

STANDARD_HEADING_ALIASES: dict[str, frozenset[str]] = {
    "professional_summary": frozenset(
        {
            "professional summary",
            "summary",
            "objective",
        }
    ),
    "skills": frozenset(
        {
            "skills",
            "technical skills",
        }
    ),
    "education": frozenset({"education"}),
    "work_experience": frozenset(
        {
            "work experience",
            "experience",
            "professional experience",
        }
    ),
    "projects": frozenset({"projects"}),
    "certifications": frozenset({"certifications"}),
}

_ALIAS_TO_SECTION: dict[str, str] = {
    alias: section_key
    for section_key, aliases in SECTION_ALIASES.items()
    for alias in aliases
}


@dataclass(frozen=True)
class ResumeSectionAnalysis:
    """
    Store detected resume-section availability and heading metadata.
    """

    available_sections: tuple[str, ...]
    missing_sections: tuple[str, ...]
    detected_headings: dict[str, str]
    standard_heading_count: int
    total_expected_sections: int

    @property
    def available_section_count(self) -> int:
        """
        Return the number of available resume sections.
        """
        return len(self.available_sections)

    @property
    def missing_section_count(self) -> int:
        """
        Return the number of missing resume sections.
        """
        return len(self.missing_sections)

    @property
    def uses_standard_headings(self) -> bool:
        """
        Return True when most detected headings use standard wording.
        """
        heading_section_count = len(
            [
                section_key
                for section_key in SECTION_ALIASES
                if section_key in self.detected_headings
            ]
        )

        if heading_section_count == 0:
            return False

        return self.standard_heading_count >= 4

    def has_section(self, section_key: str) -> bool:
        """
        Return True when the requested section key is available.
        """
        section_label = SECTION_LABELS.get(section_key)

        if section_label is None:
            return False

        return section_label in self.available_sections


def _validate_resume_text(text: object) -> str:
    """
    Validate supplied resume display text.
    """
    if not isinstance(text, str):
        raise SectionDetectionError(
            "Resume sections can only be detected from valid text."
        )

    if not text.strip():
        raise SectionDetectionError(
            "Resume sections cannot be detected from empty resume text."
        )

    return text


def _normalize_heading(line: str) -> str:
    """
    Normalize a possible section heading for alias comparison.
    """
    normalized_line = line.strip().lstrip("-* ").strip()

    if normalized_line.endswith(":"):
        normalized_line = normalized_line[:-1].strip()

    return normalized_line.lower()


def _is_short_heading_line(line: str) -> bool:
    """
    Return True when a line is short enough to be treated as a heading.
    """
    stripped_line = line.strip()

    if not stripped_line:
        return False

    if len(stripped_line) > 60:
        return False

    if len(stripped_line.split()) > 8:
        return False

    return True


def _heading_candidates(line: str) -> list[tuple[str, str]]:
    """
    Return normalized and original heading fragments to compare against aliases.
    """
    stripped_line = line.strip()

    if not stripped_line:
        return []

    candidates: list[tuple[str, str]] = []
    seen_normalized: set[str] = set()

    if _is_short_heading_line(stripped_line):
        normalized_heading = _normalize_heading(stripped_line)

        if normalized_heading not in seen_normalized:
            seen_normalized.add(normalized_heading)
            candidates.append(
                (normalized_heading, stripped_line)
            )

    if ":" in stripped_line:
        heading_prefix = stripped_line.split(":", 1)[0].strip()

        if (
            heading_prefix
            and len(heading_prefix) <= 50
        ):
            normalized_prefix = _normalize_heading(
                heading_prefix
            )

            if normalized_prefix not in seen_normalized:
                seen_normalized.add(normalized_prefix)
                candidates.append(
                    (normalized_prefix, heading_prefix)
                )

    return candidates


def _is_standard_heading(
    section_key: str,
    normalized_heading: str,
) -> bool:
    """
    Return True when the matched heading uses standard wording.
    """
    standard_aliases = STANDARD_HEADING_ALIASES.get(
        section_key,
        frozenset(),
    )

    return normalized_heading in standard_aliases


def _detect_heading_sections(
    text: str,
) -> tuple[dict[str, str], int]:
    """
    Detect section headings from resume lines.

    Returns detected headings and the count of standard headings found.
    """
    detected_headings: dict[str, str] = {}
    standard_heading_count = 0

    for line in text.splitlines():
        for (
            normalized_heading,
            original_heading,
        ) in _heading_candidates(line):
            section_key = _ALIAS_TO_SECTION.get(
                normalized_heading
            )

            if section_key is None:
                continue

            if section_key in detected_headings:
                continue

            display_heading = original_heading.rstrip(":").strip()

            detected_headings[section_key] = display_heading

            if _is_standard_heading(
                section_key,
                normalized_heading,
            ):
                standard_heading_count += 1

    return detected_headings, standard_heading_count


def detect_resume_sections(
    resume_display_text: str,
    candidate_information: CandidateInformation,
) -> ResumeSectionAnalysis:
    """
    Detect available and missing resume sections from cleaned display text.

    Missing optional sections never raise errors.
    """
    validated_text = _validate_resume_text(
        resume_display_text
    )

    detected_headings, standard_heading_count = (
        _detect_heading_sections(validated_text)
    )

    available_section_keys: list[str] = []

    if candidate_information.has_contact_information:
        available_section_keys.append(
            "contact_information"
        )

    for section_key in SECTION_ALIASES:
        if section_key in detected_headings:
            available_section_keys.append(section_key)

    missing_section_keys = [
        section_key
        for section_key in SECTION_ORDER
        if section_key not in available_section_keys
    ]

    available_sections = tuple(
        SECTION_LABELS[section_key]
        for section_key in SECTION_ORDER
        if section_key in available_section_keys
    )

    missing_sections = tuple(
        SECTION_LABELS[section_key]
        for section_key in SECTION_ORDER
        if section_key in missing_section_keys
    )

    return ResumeSectionAnalysis(
        available_sections=available_sections,
        missing_sections=missing_sections,
        detected_headings=detected_headings,
        standard_heading_count=standard_heading_count,
        total_expected_sections=len(SECTION_ORDER),
    )
