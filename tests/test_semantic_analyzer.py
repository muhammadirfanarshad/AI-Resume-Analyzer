"""
Automated tests for local semantic similarity analysis.
"""

from unittest.mock import patch

import numpy as np
import pytest

from modules.semantic_analyzer import (
    SemanticAnalysisError,
    _clamp_similarity,
    calculate_semantic_similarity,
)


class FakeSemanticModel:
    """
    Provide deterministic embeddings for offline semantic tests.
    """

    def __init__(self, embeddings: np.ndarray) -> None:
        self.embeddings = embeddings

    def encode(self, texts: list[str]) -> np.ndarray:
        return self.embeddings


class FailingSemanticModel:
    """
    Simulate a model encoding failure.
    """

    def encode(self, texts: list[str]) -> np.ndarray:
        raise RuntimeError("encoding failed")


def test_identical_vectors_return_one_hundred() -> None:
    embeddings = np.array(
        [
            [1.0, 0.0, 0.0],
            [1.0, 0.0, 0.0],
        ]
    )

    result = calculate_semantic_similarity(
        "python developer",
        "python developer",
        model=FakeSemanticModel(embeddings),
    )

    assert result.score == 100.0
    assert result.raw_similarity == 1.0


def test_orthogonal_vectors_return_zero() -> None:
    embeddings = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.0, 1.0, 0.0],
        ]
    )

    result = calculate_semantic_similarity(
        "python developer",
        "marketing manager",
        model=FakeSemanticModel(embeddings),
    )

    assert result.score == 0.0
    assert result.raw_similarity == 0.0


def test_similar_vectors_return_percentage_in_range() -> None:
    embeddings = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.8, 0.6, 0.0],
        ]
    )

    result = calculate_semantic_similarity(
        "python backend developer",
        "backend python engineer",
        model=FakeSemanticModel(embeddings),
    )

    assert 0 < result.score < 100
    assert result.score == 80.0
    assert result.raw_similarity == 0.8


def test_empty_resume_text_is_rejected() -> None:
    embeddings = np.array(
        [
            [1.0, 0.0],
            [1.0, 0.0],
        ]
    )

    with pytest.raises(
        SemanticAnalysisError,
        match="Resume matching text must not be empty",
    ):
        calculate_semantic_similarity(
            "",
            "job description text",
            model=FakeSemanticModel(embeddings),
        )


def test_empty_job_description_is_rejected() -> None:
    embeddings = np.array(
        [
            [1.0, 0.0],
            [1.0, 0.0],
        ]
    )

    with pytest.raises(
        SemanticAnalysisError,
        match="Job description matching text must not be empty",
    ):
        calculate_semantic_similarity(
            "resume text",
            "   ",
            model=FakeSemanticModel(embeddings),
        )


def test_non_string_input_is_rejected() -> None:
    with pytest.raises(
        SemanticAnalysisError,
        match="Resume matching text must be a string",
    ):
        calculate_semantic_similarity(
            None,
            "job description text",
            model=FakeSemanticModel(
                np.array([[1.0, 0.0], [1.0, 0.0]])
            ),
        )


def test_encoding_failure_is_handled_clearly() -> None:
    with pytest.raises(
        SemanticAnalysisError,
        match="Failed to encode text for semantic similarity analysis",
    ):
        calculate_semantic_similarity(
            "resume text",
            "job description text",
            model=FailingSemanticModel(),
        )


def test_clamping_works_for_unusual_values() -> None:
    embeddings = np.array(
        [
            [1.0, 0.0],
            [-1.0, 0.0],
        ]
    )

    result = calculate_semantic_similarity(
        "resume text",
        "job description text",
        model=FakeSemanticModel(embeddings),
    )

    assert result.raw_similarity == 0.0
    assert result.score == 0.0

    with patch(
        "modules.semantic_analyzer.cosine_similarity",
        return_value=np.array([[1.5]]),
    ):
        high_result = calculate_semantic_similarity(
            "resume text",
            "job description text",
            model=FakeSemanticModel(
                np.array([[1.0, 0.0], [1.0, 0.0]])
            ),
        )

    assert high_result.raw_similarity == 1.0
    assert high_result.score == 100.0


def test_clamp_similarity_helper_limits_values() -> None:
    assert _clamp_similarity(-0.5) == 0.0
    assert _clamp_similarity(1.5) == 1.0
    assert _clamp_similarity(0.42) == 0.42


def test_injected_model_avoids_actual_model_download() -> None:
    embeddings = np.array(
        [
            [1.0, 0.0, 0.0],
            [0.6, 0.8, 0.0],
        ]
    )

    with patch(
        "modules.semantic_analyzer.load_local_semantic_model"
    ) as load_model:
        result = calculate_semantic_similarity(
            "python backend developer flask postgresql git rest api",
            (
                "looking for python backend engineer with api database "
                "and git experience"
            ),
            model=FakeSemanticModel(embeddings),
        )

    load_model.assert_not_called()
    assert 0 <= result.score <= 100
