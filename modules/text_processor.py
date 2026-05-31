"""
Clean and normalize extracted resume and job-description text.

Module 7 performs reusable text preparation only.
Candidate extraction, section detection, skills matching, scoring,
database storage, report generation, and AI analysis are intentionally
excluded.
"""

from __future__ import annotations

from dataclasses import dataclass
import re
import unicodedata


class TextProcessingError(Exception):
    """
    Raised when text cannot be processed safely.
    """


_ZERO_WIDTH_PATTERN = re.compile(
    r"[\u200b\u200c\u200d\ufeff]"
)

_INLINE_WHITESPACE_PATTERN = re.compile(
    r"[ \t\f\v]+"
)

_REPEATED_WHITESPACE_PATTERN = re.compile(
    r"\s+"
)

_DISPLAY_TRANSLATION_TABLE = str.maketrans(
    {
        "\u00a0": " ",
        "\u2018": "'",
        "\u2019": "'",
        "\u201c": '"',
        "\u201d": '"',
        "\u2013": "-",
        "\u2014": "-",
        "\u2022": "-",
        "\u25cf": "-",
        "\u25aa": "-",
        "\u25e6": "-",
    }
)


@dataclass(frozen=True)
class TextProcessingResult:
    """
    Store original, readable, and matching-friendly text versions.
    """

    original_text: str
    display_text: str
    matching_text: str

    @property
    def original_character_count(self) -> int:
        """
        Return the original character count.
        """
        return len(self.original_text)

    @property
    def display_character_count(self) -> int:
        """
        Return the cleaned display-text character count.
        """
        return len(self.display_text)

    @property
    def matching_character_count(self) -> int:
        """
        Return the matching-text character count.
        """
        return len(self.matching_text)

    @property
    def display_word_count(self) -> int:
        """
        Return an approximate readable word count.
        """
        return len(self.display_text.split())

    @property
    def matching_word_count(self) -> int:
        """
        Return an approximate matching-text word count.
        """
        return len(self.matching_text.split())

    @property
    def display_line_count(self) -> int:
        """
        Return the number of lines in the cleaned display text.
        """
        return len(self.display_text.splitlines())

    def create_display_preview(
        self,
        max_characters: int = 1500,
    ) -> str:
        """
        Return a shortened preview of cleaned display text.
        """
        return _create_preview(
            text=self.display_text,
            max_characters=max_characters,
        )

    def create_matching_preview(
        self,
        max_characters: int = 1500,
    ) -> str:
        """
        Return a shortened preview of matching-friendly text.
        """
        return _create_preview(
            text=self.matching_text,
            max_characters=max_characters,
        )


def _validate_input_text(text: object) -> str:
    """
    Confirm that the supplied value is non-empty text.
    """
    if not isinstance(text, str):
        raise TextProcessingError(
            "The supplied content must be valid text."
        )

    if not text.strip():
        raise TextProcessingError(
            "The supplied text is empty and cannot be processed."
        )

    return text


def _create_preview(
    text: str,
    max_characters: int,
) -> str:
    """
    Create a shortened preview without modifying the stored text.
    """
    if max_characters <= 0:
        return ""

    if len(text) <= max_characters:
        return text

    return f"{text[:max_characters].rstrip()}\n\n[Preview shortened]"


def _normalize_bullet_prefix(line: str) -> str:
    """
    Normalize common bullet-line prefixes to a hyphen and one space.
    """
    if not line:
        return line

    if line.startswith(("-", "*")) and not line.startswith("--"):
        remaining_text = line[1:].strip()

        if remaining_text:
            return f"- {remaining_text}"

        return "-"

    return line


def clean_text_for_display(text: str) -> str:
    """
    Create a readable cleaned-text version.

    This function preserves meaningful line structure while removing
    unnecessary spacing and normalizing common punctuation.
    """
    validated_text = _validate_input_text(text)

    normalized_text = unicodedata.normalize(
        "NFKC",
        validated_text,
    )

    normalized_text = normalized_text.translate(
        _DISPLAY_TRANSLATION_TABLE
    )

    normalized_text = _ZERO_WIDTH_PATTERN.sub(
        "",
        normalized_text,
    )

    normalized_text = normalized_text.replace(
        "\r\n",
        "\n",
    ).replace(
        "\r",
        "\n",
    )

    cleaned_lines: list[str] = []

    for raw_line in normalized_text.split("\n"):
        cleaned_line = _INLINE_WHITESPACE_PATTERN.sub(
            " ",
            raw_line,
        ).strip()

        cleaned_line = _normalize_bullet_prefix(
            cleaned_line
        )

        if not cleaned_line:
            if cleaned_lines and cleaned_lines[-1] != "":
                cleaned_lines.append("")

            continue

        cleaned_lines.append(cleaned_line)

    while cleaned_lines and cleaned_lines[-1] == "":
        cleaned_lines.pop()

    display_text = "\n".join(cleaned_lines).strip()

    if not display_text:
        raise TextProcessingError(
            "No readable text remained after cleaning."
        )

    return display_text


def _create_matching_text_from_display(
    display_text: str,
) -> str:
    """
    Convert readable display text into matching-friendly text.

    Selected technical punctuation is preserved so that later modules
    can still recognize terms such as C++, C#, Node.js, .NET, CI/CD,
    and REST-API.
    """
    matching_text = display_text.lower()

    matching_text = matching_text.replace(
        "&",
        " and ",
    )

    matching_text = matching_text.replace(
        "\n",
        " ",
    )

    matching_text = re.sub(
        r"(^|\s)-\s*",
        r"\1",
        matching_text,
    )

    matching_text = re.sub(
        r"""[,:;!?()\[\]{}"'|]""",
        " ",
        matching_text,
    )

    matching_text = re.sub(
        r"(?<=\w)\.(?=\s|$)",
        " ",
        matching_text,
    )

    matching_text = re.sub(
        r"(?<!\w)\.(?!\w)",
        " ",
        matching_text,
    )

    matching_text = _REPEATED_WHITESPACE_PATTERN.sub(
        " ",
        matching_text,
    ).strip()

    if not matching_text:
        raise TextProcessingError(
            "No matching-friendly text remained after processing."
        )

    return matching_text


def clean_text_for_matching(text: str) -> str:
    """
    Create lowercase and matching-friendly text from raw content.
    """
    display_text = clean_text_for_display(text)

    return _create_matching_text_from_display(
        display_text
    )


def process_text(text: str) -> TextProcessingResult:
    """
    Produce original, display, and matching-friendly text versions.
    """
    original_text = _validate_input_text(text)

    display_text = clean_text_for_display(
        original_text
    )

    matching_text = _create_matching_text_from_display(
        display_text
    )

    return TextProcessingResult(
        original_text=original_text,
        display_text=display_text,
        matching_text=matching_text,
    )
