"""
Orchestrate the complete resume-analysis pipeline.

Module 18 centralizes analysis workflow.
SQLite persistence is handled in Module 19 via modules/database.py.
PDF report generation is intentionally excluded.
"""

from __future__ import annotations

from collections.abc import Callable
from dataclasses import dataclass

from modules.ats_analyzer import ATSAnalysis, calculate_estimated_ats_score
from modules.candidate_extractor import (
    CandidateInformation,
    extract_candidate_information,
)
from modules.completeness_analyzer import (
    ResumeCompletenessAnalysis,
    calculate_resume_completeness,
)
from modules.resume_parser import ResumeExtractionResult, extract_resume_text
from modules.score_calculator import (
    OverallMatchResult,
    SkillsMatchResult,
    calculate_overall_match_score,
    calculate_skills_match,
)
from modules.section_detector import (
    ResumeSectionAnalysis,
    detect_resume_sections,
)
from modules.semantic_analyzer import (
    SemanticSimilarityAnalysis,
    calculate_semantic_similarity,
)
from modules.skills_extractor import ExtractedSkills, extract_skills
from modules.suggestion_generator import (
    SuggestionsResult,
    generate_resume_suggestions,
)
from modules.text_processor import TextProcessingResult, process_text


ProgressCallback = Callable[[str, float], None]


@dataclass(frozen=True)
class ResumeAnalysisResult:
    """
    Store the complete resume-analysis pipeline output.
    """

    extraction_result: ResumeExtractionResult
    processed_resume_text: TextProcessingResult
    processed_job_description: TextProcessingResult
    candidate_information: CandidateInformation
    section_analysis: ResumeSectionAnalysis
    resume_skills: ExtractedSkills
    required_job_skills: ExtractedSkills
    skills_match_result: SkillsMatchResult
    completeness_analysis: ResumeCompletenessAnalysis
    ats_analysis: ATSAnalysis
    semantic_analysis: SemanticSimilarityAnalysis
    overall_match_result: OverallMatchResult
    suggestions_result: SuggestionsResult


def _report_progress(
    progress_callback: ProgressCallback | None,
    step_label: str,
    step_number: int,
    total_steps: int,
) -> None:
    """
    Report pipeline progress when a callback is supplied.
    """
    if progress_callback is not None:
        progress_callback(
            step_label,
            step_number / total_steps,
        )


def analyze_resume(
    uploaded_resume: object,
    job_description: str,
    semantic_model: object | None = None,
    progress_callback: ProgressCallback | None = None,
) -> ResumeAnalysisResult:
    """
    Run the full resume-analysis pipeline against a job description.
    """
    total_steps = 13

    _report_progress(
        progress_callback,
        "Extracting resume text...",
        1,
        total_steps,
    )
    extraction_result = extract_resume_text(uploaded_resume)

    _report_progress(
        progress_callback,
        "Cleaning resume text...",
        2,
        total_steps,
    )
    processed_resume_text = process_text(extraction_result.text)

    _report_progress(
        progress_callback,
        "Cleaning job description...",
        3,
        total_steps,
    )
    processed_job_description = process_text(job_description)

    _report_progress(
        progress_callback,
        "Extracting candidate information...",
        4,
        total_steps,
    )
    candidate_information = extract_candidate_information(
        processed_resume_text.display_text
    )

    _report_progress(
        progress_callback,
        "Detecting resume sections...",
        5,
        total_steps,
    )
    section_analysis = detect_resume_sections(
        processed_resume_text.display_text,
        candidate_information,
    )

    _report_progress(
        progress_callback,
        "Extracting resume skills...",
        6,
        total_steps,
    )
    resume_skills = extract_skills(
        processed_resume_text.matching_text
    )

    _report_progress(
        progress_callback,
        "Extracting required job skills...",
        7,
        total_steps,
    )
    required_job_skills = extract_skills(
        processed_job_description.matching_text
    )

    _report_progress(
        progress_callback,
        "Comparing matched and missing skills...",
        8,
        total_steps,
    )
    skills_match_result = calculate_skills_match(
        resume_skills,
        required_job_skills,
    )

    _report_progress(
        progress_callback,
        "Calculating resume completeness score...",
        9,
        total_steps,
    )
    completeness_analysis = calculate_resume_completeness(
        section_analysis,
    )

    _report_progress(
        progress_callback,
        "Calculating estimated ATS compatibility score...",
        10,
        total_steps,
    )
    ats_analysis = calculate_estimated_ats_score(
        processed_resume_text.display_text,
        candidate_information,
        section_analysis,
        skills_match_result,
    )

    _report_progress(
        progress_callback,
        "Running local AI semantic analysis...",
        11,
        total_steps,
    )
    semantic_analysis = calculate_semantic_similarity(
        processed_resume_text.matching_text,
        processed_job_description.matching_text,
        model=semantic_model,
    )

    _report_progress(
        progress_callback,
        "Calculating overall match score...",
        12,
        total_steps,
    )
    overall_match_result = calculate_overall_match_score(
        skills_match_result.skills_match_score,
        semantic_analysis.score,
        ats_analysis.score,
        completeness_analysis.score,
    )

    _report_progress(
        progress_callback,
        "Generating improvement suggestions...",
        13,
        total_steps,
    )
    suggestions_result = generate_resume_suggestions(
        processed_resume_text.display_text,
        candidate_information,
        section_analysis,
        completeness_analysis,
        ats_analysis,
        skills_match_result,
        overall_match_result,
    )

    return ResumeAnalysisResult(
        extraction_result=extraction_result,
        processed_resume_text=processed_resume_text,
        processed_job_description=processed_job_description,
        candidate_information=candidate_information,
        section_analysis=section_analysis,
        resume_skills=resume_skills,
        required_job_skills=required_job_skills,
        skills_match_result=skills_match_result,
        completeness_analysis=completeness_analysis,
        ats_analysis=ats_analysis,
        semantic_analysis=semantic_analysis,
        overall_match_result=overall_match_result,
        suggestions_result=suggestions_result,
    )
