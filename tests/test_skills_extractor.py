"""
Automated tests for dataset-driven skill extraction.
"""

import pytest

from modules.skills_dataset import (
    SkillDefinition,
    SkillsDataset,
)
from modules.skills_extractor import (
    SkillsExtractionError,
    extract_skills,
)


def _build_test_dataset(
    skills: list[SkillDefinition],
) -> SkillsDataset:
    return SkillsDataset(skills=tuple(skills))


def test_empty_text_is_rejected() -> None:
    with pytest.raises(
        SkillsExtractionError,
        match="empty text",
    ):
        extract_skills("   ")


def test_non_string_input_is_rejected() -> None:
    with pytest.raises(
        SkillsExtractionError,
        match="valid text",
    ):
        extract_skills(123)  # type: ignore[arg-type]


def test_python_is_extracted() -> None:
    result = extract_skills(
        "experienced python developer"
    )

    assert "python" in result.skill_names


def test_multiword_skill_is_extracted() -> None:
    result = extract_skills(
        "background in machine learning and data analysis"
    )

    assert "machine learning" in result.skill_names
    assert "data analysis" in result.skill_names


def test_restful_apis_alias_maps_to_rest_api() -> None:
    result = extract_skills(
        "built restful apis for mobile clients"
    )

    assert result.skill_names == ("rest api",)


def test_gcp_alias_maps_to_google_cloud_platform() -> None:
    result = extract_skills(
        "deployed services on gcp"
    )

    assert result.skill_names == (
        "google cloud platform",
    )


def test_duplicate_aliases_produce_one_canonical_skill() -> None:
    result = extract_skills(
        "python python developer"
    )

    assert result.skill_names == ("python",)


def test_java_does_not_match_inside_javascript() -> None:
    result = extract_skills(
        "strong javascript and typescript experience"
    )

    assert "java" not in result.skill_names
    assert "javascript" in result.skill_names
    assert "typescript" in result.skill_names


def test_c_does_not_match_inside_unrelated_words() -> None:
    result = extract_skills(
        "experience recruitment analytics processing"
    )

    assert "c" not in result.skill_names


def test_c_is_extracted_when_standalone() -> None:
    result = extract_skills(
        "languages include c and python"
    )

    assert "c" in result.skill_names
    assert "python" in result.skill_names


def test_technical_skill_c_plus_plus_is_extracted() -> None:
    result = extract_skills(
        "proficient in c++ and stl"
    )

    assert "c++" in result.skill_names
    assert "c" not in result.skill_names


def test_technical_skill_c_sharp_is_extracted() -> None:
    result = extract_skills(
        "experience with c# and c sharp"
    )

    assert "c#" in result.skill_names


def test_technical_skill_node_js_is_extracted() -> None:
    result = extract_skills(
        "backend developer using node.js"
    )

    assert "node.js" in result.skill_names


def test_technical_skill_ci_cd_is_extracted() -> None:
    result = extract_skills(
        "implemented ci/cd pipelines"
    )

    assert "ci/cd" in result.skill_names


def test_technical_skill_dotnet_pattern_is_safe() -> None:
    dataset = _build_test_dataset(
        [
            SkillDefinition(
                name=".net",
                category="backend_frameworks",
                aliases=(".net", "dotnet"),
            )
        ]
    )

    result = extract_skills(
        "built services with .net core",
        dataset=dataset,
    )

    assert result.skill_names == (".net",)


def test_skills_are_grouped_by_category() -> None:
    result = extract_skills(
        "python react docker communication"
    )

    assert result.skills_by_category["programming_languages"] == (
        "python",
    )
    assert result.skills_by_category["web_frontend"] == (
        "react",
    )
    assert result.skills_by_category["cloud_and_devops"] == (
        "docker",
    )
    assert result.skills_by_category["soft_skills"] == (
        "communication",
    )


def test_text_with_no_known_skills_returns_empty_result() -> None:
    result = extract_skills(
        "general office administration duties"
    )

    assert result.is_empty
    assert result.count == 0
    assert result.skill_names == ()
    assert result.skills_by_category == {}


def test_extraction_order_is_deterministic() -> None:
    result = extract_skills(
        "docker python git communication"
    )

    assert result.skill_names == (
        "docker",
        "python",
        "git",
        "communication",
    )


def test_direct_verification_sample() -> None:
    result = extract_skills(
        "python restful apis gcp docker javascript node.js c++ ci/cd"
    )

    assert "python" in result.skill_names
    assert "rest api" in result.skill_names
    assert "google cloud platform" in result.skill_names
    assert "docker" in result.skill_names
    assert "javascript" in result.skill_names
    assert "node.js" in result.skill_names
    assert "c++" in result.skill_names
    assert "ci/cd" in result.skill_names
