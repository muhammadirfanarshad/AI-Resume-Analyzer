"""
Extract basic candidate information from cleaned resume display text.

Module 8 performs conservative contact-information extraction only.
Resume-section detection, skills extraction, scoring, database storage,
PDF reports, and AI analysis are intentionally excluded.
"""

from __future__ import annotations

from dataclasses import dataclass
import re


class CandidateExtractionError(Exception):
    """
    Raised when candidate information cannot be processed safely.
    """


_EMAIL_PATTERN = re.compile(
    r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b",
    re.IGNORECASE,
)

_PHONE_PATTERN = re.compile(
    r"""
    (?<![\w@])
    (?:\+?\d{1,3}[\s().-]*)?
    (?:\d[\s().-]*){8,14}
    \d
    (?!\w)
    """,
    re.VERBOSE,
)

_URL_PATTERN = re.compile(
    r"""
    (?:
        (?:https?://|www\.)[^\s<>()]+
        |
        (?:
            [a-z0-9-]+\.
        )+
        (?:
            com|net|org|io|co|pk|dev|me|app|tech|site
        )
        (?:/[^\s<>()]*)?
    )
    """,
    re.IGNORECASE | re.VERBOSE,
)

_NAME_WORD_PATTERN = re.compile(
    r"^[A-Za-z][A-Za-z.'-]*$"
)

_NAME_BLOCKLIST = {
    "resume",
    "curriculum",
    "vitae",
    "cv",
    "profile",
    "summary",
    "objective",
    "contact",
    "details",
    "email",
    "phone",
    "mobile",
    "address",
    "linkedin",
    "github",
    "portfolio",
    "website",
    "skills",
    "education",
    "experience",
    "projects",
    "certifications",
    "developer",
    "engineer",
    "designer",
    "manager",
    "student",
    "analyst",
    "consultant",
    "specialist",
    "intern",
    "freelancer",
}


@dataclass(frozen=True)
class CandidateInformation:
    """
    Store extracted candidate details.

    Primary values use the first unique detected value.
    Full tuples preserve all unique matches for possible future use.
    """

    name: str | None
    email: str | None
    phone: str | None
    linkedin_url: str | None
    github_url: str | None
    portfolio_url: str | None
    all_emails: tuple[str, ...]
    all_phones: tuple[str, ...]
    all_urls: tuple[str, ...]

    @property
    def has_contact_information(self) -> bool:
        """
        Return True if an email address or phone number was detected.
        """
        return bool(self.email or self.phone)

    @property
    def has_profile_links(self) -> bool:
        """
        Return True if at least one profile or portfolio URL was detected.
        """
        return bool(
            self.linkedin_url
            or self.github_url
            or self.portfolio_url
        )

    def display_value(
        self,
        value: str | None,
    ) -> str:
        """
        Return a user-friendly value for the Streamlit interface.
        """
        return value or "Not detected"


def _validate_resume_text(text: object) -> str:
    """
    Validate supplied resume display text.
    """
    if not isinstance(text, str):
        raise CandidateExtractionError(
            "Candidate information can only be extracted from valid text."
        )

    if not text.strip():
        raise CandidateExtractionError(
            "Candidate information cannot be extracted from empty resume text."
        )

    return text


def _unique_preserving_order(
    values: list[str],
    *,
    case_insensitive: bool = True,
) -> tuple[str, ...]:
    """
    Remove duplicate values while preserving the original order.
    """
    unique_values: list[str] = []
    seen_values: set[str] = set()

    for value in values:
        cleaned_value = value.strip()

        if not cleaned_value:
            continue

        comparison_value = (
            cleaned_value.lower()
            if case_insensitive
            else cleaned_value
        )

        if comparison_value in seen_values:
            continue

        seen_values.add(comparison_value)
        unique_values.append(cleaned_value)

    return tuple(unique_values)


def _extract_emails(text: str) -> tuple[str, ...]:
    """
    Extract unique lowercase email addresses.
    """
    emails = [
        match.group(0).lower()
        for match in _EMAIL_PATTERN.finditer(text)
    ]

    return _unique_preserving_order(emails)


def _normalize_phone_number(
    raw_phone_number: str,
) -> str | None:
    """
    Remove visual formatting and keep a valid normalized phone number.
    """
    cleaned_phone_number = raw_phone_number.strip()

    has_leading_plus = cleaned_phone_number.startswith("+")

    digits_only = re.sub(
        r"\D",
        "",
        cleaned_phone_number,
    )

    if not 10 <= len(digits_only) <= 15:
        return None

    if has_leading_plus:
        return f"+{digits_only}"

    return digits_only


def _extract_phone_numbers(
    text: str,
) -> tuple[str, ...]:
    """
    Extract unique normalized phone numbers.
    """
    normalized_numbers: list[str] = []

    for match in _PHONE_PATTERN.finditer(text):
        normalized_phone = _normalize_phone_number(
            match.group(0)
        )

        if normalized_phone:
            normalized_numbers.append(
                normalized_phone
            )

    return _unique_preserving_order(
        normalized_numbers,
        case_insensitive=False,
    )


def _normalize_url(
    raw_url: str,
) -> str:
    """
    Normalize a detected URL and add a protocol if missing.
    """
    cleaned_url = raw_url.strip().rstrip(
        ".,;:!?)]}'\""
    )

    if not cleaned_url.lower().startswith(
        ("http://", "https://")
    ):
        cleaned_url = f"https://{cleaned_url}"

    return cleaned_url


def _extract_urls(
    text: str,
) -> tuple[str, ...]:
    """
    Extract unique normalized URLs.

    Email-domain fragments are skipped.
    """
    urls: list[str] = []

    for match in _URL_PATTERN.finditer(text):
        start_index = match.start()

        if (
            start_index > 0
            and text[start_index - 1] == "@"
        ):
            continue

        normalized_url = _normalize_url(
            match.group(0)
        )

        urls.append(normalized_url)

    return _unique_preserving_order(urls)


def _select_profile_urls(
    urls: tuple[str, ...],
) -> tuple[str | None, str | None, str | None]:
    """
    Select primary LinkedIn, GitHub, and portfolio URLs.
    """
    linkedin_url: str | None = None
    github_url: str | None = None
    portfolio_url: str | None = None

    for url in urls:
        lowercase_url = url.lower()

        if (
            linkedin_url is None
            and "linkedin.com/in/" in lowercase_url
        ):
            linkedin_url = url
            continue

        if (
            github_url is None
            and "github.com/" in lowercase_url
        ):
            github_url = url
            continue

        if (
            portfolio_url is None
            and "linkedin.com/" not in lowercase_url
            and "github.com/" not in lowercase_url
        ):
            portfolio_url = url

    return (
        linkedin_url,
        github_url,
        portfolio_url,
    )


def _contains_phone_number(line: str) -> bool:
    """
    Return True if a likely phone number exists in the line.
    """
    return bool(
        _extract_phone_numbers(line)
    )


def _is_likely_candidate_name(
    line: str,
) -> bool:
    """
    Apply conservative rules to identify a likely candidate name.
    """
    candidate_line = line.strip().lstrip("-* ").strip()

    if not candidate_line:
        return False

    if len(candidate_line) > 60:
        return False

    if any(
        symbol in candidate_line
        for symbol in (
            "@",
            ":",
            "|",
            "/",
            "\\",
        )
    ):
        return False

    if re.search(r"\d", candidate_line):
        return False

    if _EMAIL_PATTERN.search(candidate_line):
        return False

    if _URL_PATTERN.search(candidate_line):
        return False

    if _contains_phone_number(candidate_line):
        return False

    words = candidate_line.split()

    if not 2 <= len(words) <= 4:
        return False

    lowercase_words = {
        word.lower().strip(".'-")
        for word in words
    }

    if lowercase_words & _NAME_BLOCKLIST:
        return False

    return all(
        _NAME_WORD_PATTERN.fullmatch(word)
        for word in words
    )


def _extract_candidate_name(
    text: str,
) -> str | None:
    """
    Search the first few meaningful lines for a likely candidate name.
    """
    meaningful_lines = [
        line.strip()
        for line in text.splitlines()
        if line.strip()
    ]

    for line in meaningful_lines[:12]:
        if _is_likely_candidate_name(line):
            return line.strip().lstrip("-* ").strip()

    return None


def extract_candidate_information(
    resume_display_text: str,
) -> CandidateInformation:
    """
    Extract basic candidate information from cleaned resume display text.

    Missing values are returned as None instead of being guessed.
    """
    validated_text = _validate_resume_text(
        resume_display_text
    )

    emails = _extract_emails(validated_text)
    phone_numbers = _extract_phone_numbers(
        validated_text
    )
    urls = _extract_urls(validated_text)

    (
        linkedin_url,
        github_url,
        portfolio_url,
    ) = _select_profile_urls(urls)

    return CandidateInformation(
        name=_extract_candidate_name(
            validated_text
        ),
        email=emails[0] if emails else None,
        phone=(
            phone_numbers[0]
            if phone_numbers
            else None
        ),
        linkedin_url=linkedin_url,
        github_url=github_url,
        portfolio_url=portfolio_url,
        all_emails=emails,
        all_phones=phone_numbers,
        all_urls=urls,
    )
