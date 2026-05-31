"""
Calculate AI Semantic Similarity Score using a free local model.

Module 15 performs local semantic similarity scoring only.
Overall scoring, database storage, and PDF reports are intentionally excluded.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity

from config import LOCAL_AI_MODEL_NAME


class SemanticAnalysisError(Exception):
    """
    Raised when semantic similarity analysis cannot be processed safely.
    """


@dataclass(frozen=True)
class SemanticSimilarityAnalysis:
    """
    Store semantic similarity results.
    """

    score: float
    raw_similarity: float
    model_name: str


@lru_cache(maxsize=1)
def load_local_semantic_model() -> SentenceTransformer:
    """
    Load and cache the configured local semantic model.
    """
    try:
        return SentenceTransformer(LOCAL_AI_MODEL_NAME)
    except Exception as error:
        raise SemanticAnalysisError(
            "Failed to load local semantic model "
            f"'{LOCAL_AI_MODEL_NAME}': {error}"
        ) from error


def _validate_matching_text(text: str, field_name: str) -> str:
    """
    Validate that matching text is a non-empty string.
    """
    if not isinstance(text, str):
        raise SemanticAnalysisError(
            f"{field_name} must be a string."
        )

    cleaned_text = text.strip()

    if not cleaned_text:
        raise SemanticAnalysisError(
            f"{field_name} must not be empty."
        )

    return cleaned_text


def _clamp_similarity(value: float) -> float:
    """
    Clamp cosine similarity to a dashboard-friendly 0.0 to 1.0 range.
    """
    return max(0.0, min(1.0, float(value)))


def calculate_semantic_similarity(
    resume_matching_text: str,
    job_description_matching_text: str,
    model: object | None = None,
) -> SemanticSimilarityAnalysis:
    """
    Compare resume and job-description matching text using cosine similarity.
    """
    resume_text = _validate_matching_text(
        resume_matching_text,
        "Resume matching text",
    )
    job_text = _validate_matching_text(
        job_description_matching_text,
        "Job description matching text",
    )

    active_model = model if model is not None else load_local_semantic_model()

    try:
        embeddings = active_model.encode([resume_text, job_text])
    except Exception as error:
        raise SemanticAnalysisError(
            "Failed to encode text for semantic similarity analysis: "
            f"{error}"
        ) from error

    raw_similarity = float(
        cosine_similarity(
            [embeddings[0]],
            [embeddings[1]],
        )[0][0]
    )
    clamped_similarity = _clamp_similarity(raw_similarity)
    score = round(clamped_similarity * 100, 2)

    return SemanticSimilarityAnalysis(
        score=score,
        raw_similarity=clamped_similarity,
        model_name=LOCAL_AI_MODEL_NAME,
    )
