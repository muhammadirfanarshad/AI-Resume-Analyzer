"""
Automated tests for the local skills dataset loader and validator.
"""

import json
from pathlib import Path

import pytest

from modules.skills_dataset import (
    REQUIRED_CATEGORIES,
    SkillsDatasetError,
    load_skills_dataset,
)


def test_real_dataset_loads_successfully() -> None:
    dataset = load_skills_dataset()

    assert dataset.skill_count >= 80
    assert dataset.category_count == 10


def test_dataset_contains_all_required_categories() -> None:
    dataset = load_skills_dataset()

    dataset_categories = {
        skill.category
        for skill in dataset.skills
    }

    for category_name in REQUIRED_CATEGORIES:
        assert category_name in dataset_categories


def test_dataset_contains_at_least_eighty_canonical_skills() -> None:
    dataset = load_skills_dataset()

    assert dataset.skill_count >= 80


def test_canonical_names_are_lowercase() -> None:
    dataset = load_skills_dataset()

    for skill in dataset.skills:
        assert skill.name == skill.name.lower()


def test_aliases_are_lowercase() -> None:
    dataset = load_skills_dataset()

    for skill in dataset.skills:
        for alias in skill.aliases:
            assert alias == alias.lower()


def test_canonical_name_exists_in_aliases() -> None:
    dataset = load_skills_dataset()

    for skill in dataset.skills:
        assert skill.name in skill.aliases


def test_get_skill_returns_python_skill() -> None:
    dataset = load_skills_dataset()

    python_skill = dataset.get_skill("python")

    assert python_skill is not None
    assert python_skill.name == "python"
    assert python_skill.category == "programming_languages"


def test_get_skill_returns_none_for_unknown_skill() -> None:
    dataset = load_skills_dataset()

    assert dataset.get_skill("unknown") is None


def test_get_skill_rest_api_is_available() -> None:
    dataset = load_skills_dataset()

    rest_api_skill = dataset.get_skill("rest api")

    assert rest_api_skill is not None
    assert "rest apis" in rest_api_skill.aliases


def test_missing_file_is_rejected(
    tmp_path: Path,
) -> None:
    missing_path = tmp_path / "missing_skills.json"

    with pytest.raises(
        SkillsDatasetError,
        match="not found",
    ):
        load_skills_dataset(missing_path)


def test_invalid_json_is_rejected(
    tmp_path: Path,
) -> None:
    invalid_path = tmp_path / "invalid.json"
    invalid_path.write_text(
        "{ invalid json",
        encoding="utf-8",
    )

    with pytest.raises(
        SkillsDatasetError,
        match="invalid JSON",
    ):
        load_skills_dataset(invalid_path)


def test_missing_aliases_is_rejected(
    tmp_path: Path,
) -> None:
    dataset_path = tmp_path / "skills.json"
    dataset_path.write_text(
        json.dumps(
            {
                "categories": {
                    "programming_languages": [
                        {"name": "python"}
                    ]
                }
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(
        SkillsDatasetError,
        match="missing aliases",
    ):
        load_skills_dataset(dataset_path)


def test_duplicate_canonical_skill_is_rejected(
    tmp_path: Path,
) -> None:
    dataset_path = tmp_path / "skills.json"
    dataset_path.write_text(
        json.dumps(
            {
                "categories": {
                    "programming_languages": [
                        {
                            "name": "python",
                            "aliases": ["python"],
                        },
                        {
                            "name": "python",
                            "aliases": ["python"],
                        },
                    ]
                }
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(
        SkillsDatasetError,
        match="Duplicate canonical skill name",
    ):
        load_skills_dataset(dataset_path)


def test_canonical_name_must_appear_in_aliases(
    tmp_path: Path,
) -> None:
    dataset_path = tmp_path / "skills.json"
    dataset_path.write_text(
        json.dumps(
            {
                "categories": {
                    "programming_languages": [
                        {
                            "name": "python",
                            "aliases": ["py"],
                        }
                    ]
                }
            }
        ),
        encoding="utf-8",
    )

    with pytest.raises(
        SkillsDatasetError,
        match="must appear in its aliases",
    ):
        load_skills_dataset(dataset_path)
