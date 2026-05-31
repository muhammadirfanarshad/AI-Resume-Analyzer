"""
Load and validate the local categorized skills dataset.

Module 10 provides dataset loading and validation only.
Skills extraction, matching, scoring, database storage, and AI analysis
are intentionally excluded.
"""

from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path


class SkillsDatasetError(Exception):
    """
    Raised when the skills dataset cannot be loaded or validated.
    """


REQUIRED_CATEGORIES: tuple[str, ...] = (
    "programming_languages",
    "web_frontend",
    "backend_frameworks",
    "mobile_development",
    "databases",
    "data_and_ai",
    "cloud_and_devops",
    "testing_and_tools",
    "design_and_product",
    "soft_skills",
)


@dataclass(frozen=True)
class SkillDefinition:
    """
    Store one canonical skill and its searchable aliases.
    """

    name: str
    category: str
    aliases: tuple[str, ...]


@dataclass(frozen=True)
class SkillsDataset:
    """
    Store validated skills grouped by category.
    """

    skills: tuple[SkillDefinition, ...]

    @property
    def skill_count(self) -> int:
        """
        Return the total number of canonical skills.
        """
        return len(self.skills)

    @property
    def category_count(self) -> int:
        """
        Return the number of unique skill categories.
        """
        return len(
            {
                skill.category
                for skill in self.skills
            }
        )

    def get_skill(
        self,
        canonical_name: str,
    ) -> SkillDefinition | None:
        """
        Return a skill by canonical name.
        """
        normalized_name = canonical_name.strip().lower()

        for skill in self.skills:
            if skill.name == normalized_name:
                return skill

        return None


def _validate_non_empty_string(
    value: object,
    field_name: str,
) -> str:
    """
    Validate that a value is a non-empty string.
    """
    if not isinstance(value, str):
        raise SkillsDatasetError(
            f"Each skill {field_name} must be a string."
        )

    cleaned_value = value.strip()

    if not cleaned_value:
        raise SkillsDatasetError(
            f"Each skill {field_name} must not be empty."
        )

    return cleaned_value


def _validate_skill_item(
    skill_item: object,
    category_name: str,
    seen_names: set[str],
) -> SkillDefinition:
    """
    Validate one skill item from the JSON dataset.
    """
    if not isinstance(skill_item, dict):
        raise SkillsDatasetError(
            f"Each skill in category '{category_name}' must be an object."
        )

    raw_name = skill_item.get("name")
    raw_aliases = skill_item.get("aliases")

    if raw_name is None:
        raise SkillsDatasetError(
            f"A skill in category '{category_name}' is missing a name."
        )

    if raw_aliases is None:
        raise SkillsDatasetError(
            f"A skill in category '{category_name}' is missing aliases."
        )

    if not isinstance(raw_aliases, list):
        raise SkillsDatasetError(
            f"Aliases for skill '{raw_name}' must be a list."
        )

    if not raw_aliases:
        raise SkillsDatasetError(
            f"Aliases for skill '{raw_name}' must not be empty."
        )

    canonical_name = _validate_non_empty_string(
        raw_name,
        "name",
    ).lower()

    if canonical_name != canonical_name.strip():
        raise SkillsDatasetError(
            f"Skill name '{canonical_name}' must be lowercase."
        )

    if canonical_name in seen_names:
        raise SkillsDatasetError(
            f"Duplicate canonical skill name detected: '{canonical_name}'."
        )

    normalized_aliases: list[str] = []
    seen_aliases: set[str] = set()

    for alias_item in raw_aliases:
        alias = _validate_non_empty_string(
            alias_item,
            "alias",
        ).lower()

        if alias in seen_aliases:
            raise SkillsDatasetError(
                f"Duplicate alias '{alias}' found for skill '{canonical_name}'."
            )

        seen_aliases.add(alias)
        normalized_aliases.append(alias)

    if canonical_name not in normalized_aliases:
        raise SkillsDatasetError(
            f"Canonical name '{canonical_name}' must appear in its aliases."
        )

    seen_names.add(canonical_name)

    return SkillDefinition(
        name=canonical_name,
        category=category_name,
        aliases=tuple(normalized_aliases),
    )


def _parse_skills_data(
    raw_data: object,
) -> SkillsDataset:
    """
    Parse and validate raw JSON data into a SkillsDataset object.
    """
    if not isinstance(raw_data, dict):
        raise SkillsDatasetError(
            "The skills dataset root must be a JSON object."
        )

    categories = raw_data.get("categories")

    if categories is None:
        raise SkillsDatasetError(
            "The skills dataset must contain a 'categories' object."
        )

    if not isinstance(categories, dict):
        raise SkillsDatasetError(
            "The 'categories' field must be a JSON object."
        )

    skills: list[SkillDefinition] = []
    seen_names: set[str] = set()

    for category_name, skill_items in categories.items():
        if not isinstance(category_name, str) or not category_name.strip():
            raise SkillsDatasetError(
                "Each category name must be a non-empty string."
            )

        if not isinstance(skill_items, list):
            raise SkillsDatasetError(
                f"Category '{category_name}' must contain a list of skills."
            )

        for skill_item in skill_items:
            skills.append(
                _validate_skill_item(
                    skill_item=skill_item,
                    category_name=category_name,
                    seen_names=seen_names,
                )
            )

    return SkillsDataset(
        skills=tuple(skills),
    )


def load_skills_dataset(
    path: str | Path = "data/skills.json",
) -> SkillsDataset:
    """
    Load and validate the local skills dataset from JSON.
    """
    dataset_path = Path(path)

    if not dataset_path.exists():
        raise SkillsDatasetError(
            f"Skills dataset file not found: {dataset_path}"
        )

    try:
        raw_text = dataset_path.read_text(
            encoding="utf-8",
        )
    except OSError as error:
        raise SkillsDatasetError(
            f"Skills dataset file could not be read: {dataset_path}"
        ) from error

    try:
        raw_data = json.loads(raw_text)
    except json.JSONDecodeError as error:
        raise SkillsDatasetError(
            f"Skills dataset contains invalid JSON: {dataset_path}"
        ) from error

    return _parse_skills_data(raw_data)
