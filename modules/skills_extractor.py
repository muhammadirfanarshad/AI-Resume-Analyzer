"""
Extract recognized skills from resume and job-description matching text.

Module 11 performs dataset-driven skill extraction only.
Skills matching, scoring, database storage, PDF reports, and AI analysis
are intentionally excluded.
"""

from __future__ import annotations

from dataclasses import dataclass
import re

from modules.skills_dataset import (
    REQUIRED_CATEGORIES,
    SkillDefinition,
    SkillsDataset,
    load_skills_dataset,
)


class SkillsExtractionError(Exception):
    """
    Raised when skill extraction cannot be processed safely.
    """


@dataclass(frozen=True)
class ExtractedSkills:
    """
    Store canonical skills extracted from matching-friendly text.
    """

    skill_names: tuple[str, ...]
    skills_by_category: dict[str, tuple[str, ...]]

    @property
    def count(self) -> int:
        """
        Return the number of extracted canonical skills.
        """
        return len(self.skill_names)

    @property
    def is_empty(self) -> bool:
        """
        Return True when no recognized skills were found.
        """
        return not self.skill_names


def _validate_matching_text(text: object) -> str:
    """
    Validate supplied matching-friendly text.
    """
    if not isinstance(text, str):
        raise SkillsExtractionError(
            "Skills can only be extracted from valid text."
        )

    if not text.strip():
        raise SkillsExtractionError(
            "Skills cannot be extracted from empty text."
        )

    return text


def _build_alias_pattern(alias: str) -> re.Pattern[str]:
    """
    Build a safe regular-expression pattern for one skill alias.
    """
    escaped_alias = re.escape(alias)

    if re.search(r"[+.#/\\-]", alias):
        return re.compile(
            rf"(?<![\w]){escaped_alias}(?![\w])"
        )

    if " " in alias:
        return re.compile(
            rf"(?<![\w]){escaped_alias}(?![\w])"
        )

    return re.compile(
        rf"(?<!\w){escaped_alias}(?!\w)"
    )


def _find_first_alias_position(
    text: str,
    skill: SkillDefinition,
) -> int | None:
    """
    Return the earliest safe match position for a skill alias.
    """
    earliest_position: int | None = None

    for alias in sorted(
        skill.aliases,
        key=len,
        reverse=True,
    ):
        pattern = _build_alias_pattern(alias)
        match = pattern.search(text)

        if match is None:
            continue

        position = match.start()

        if (
            earliest_position is None
            or position < earliest_position
        ):
            earliest_position = position

    return earliest_position


def _collect_skill_matches(
    text: str,
    dataset: SkillsDataset,
) -> list[tuple[int, int, str, int]]:
    """
    Collect non-overlapping skill matches ordered by position.
    """
    candidates: list[tuple[int, int, str, int]] = []

    for skill in dataset.skills:
        for alias in skill.aliases:
            pattern = _build_alias_pattern(alias)

            for match in pattern.finditer(text):
                candidates.append(
                    (
                        match.start(),
                        match.end(),
                        skill.name,
                        len(alias),
                    )
                )

    candidates.sort(
        key=lambda item: (
            item[0],
            -item[3],
        )
    )

    claimed_ranges: list[tuple[int, int]] = []
    matched_positions: dict[str, int] = {}

    for start, end, skill_name, _ in candidates:
        overlaps = any(
            not (end <= range_start or start >= range_end)
            for range_start, range_end in claimed_ranges
        )

        if overlaps:
            continue

        if skill_name in matched_positions:
            continue

        claimed_ranges.append((start, end))
        matched_positions[skill_name] = start

    return sorted(
        (
            (position, skill_name)
            for skill_name, position in matched_positions.items()
        ),
        key=lambda item: item[0],
    )


def _group_skills_by_category(
    skill_names: tuple[str, ...],
    dataset: SkillsDataset,
) -> dict[str, tuple[str, ...]]:
    """
    Group extracted skills by dataset category while preserving order.
    """
    grouped: dict[str, list[str]] = {}

    for skill_name in skill_names:
        skill = dataset.get_skill(skill_name)

        if skill is None:
            continue

        grouped.setdefault(
            skill.category,
            [],
        ).append(skill_name)

    ordered_groups: dict[str, tuple[str, ...]] = {}

    for category_name in REQUIRED_CATEGORIES:
        category_skills = grouped.get(category_name)

        if category_skills:
            ordered_groups[category_name] = tuple(
                category_skills
            )

    return ordered_groups


def extract_skills(
    matching_text: str,
    dataset: SkillsDataset | None = None,
) -> ExtractedSkills:
    """
    Extract canonical skills from matching-friendly text.
    """
    validated_text = _validate_matching_text(
        matching_text
    )

    active_dataset = (
        dataset
        if dataset is not None
        else load_skills_dataset()
    )

    matched_items = _collect_skill_matches(
        validated_text,
        active_dataset,
    )

    skill_names = tuple(
        skill_name
        for _, skill_name in matched_items
    )

    return ExtractedSkills(
        skill_names=skill_names,
        skills_by_category=_group_skills_by_category(
            skill_names,
            active_dataset,
        ),
    )
