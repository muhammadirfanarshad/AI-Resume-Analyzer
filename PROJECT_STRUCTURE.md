# AI-Based Resume Analyzer

## Project Structure Guide

This document explains the purpose of each file and folder.

---

## Root Files

| File | Purpose |
|---|---|
| `PROJECT_SCOPE.md` | Defines included features, excluded features, constraints, and score formulas |
| `SETUP.md` | Explains how to create and activate the Python environment |
| `requirements.txt` | Lists direct Python dependencies |
| `.gitignore` | Prevents local and generated files from being committed |
| `README.md` | Explains project overview, setup, run instructions, and limitations |
| `DEMONSTRATION.md` | Provides the live demo script, talking points, and evaluation flow |
| `SUBMISSION_CHECKLIST.md` | Final pre-submission checklist with automated and manual verification steps |
| `app.py` | Main Streamlit application entry point |
| `config.py` | Stores shared configuration values |

---

## Feature Modules

| File | Purpose |
|---|---|
| `modules/file_validator.py` | Validates uploaded resume format and size |
| `modules/resume_parser.py` | Extracts readable text and basic metadata from PDF and DOCX resumes, including DOCX table content |
| `modules/text_processor.py` | Preserves original text and generates readable display text and lowercase matching-friendly text |
| `modules/candidate_extractor.py` | Extracts likely candidate name, email address, phone number, LinkedIn URL, GitHub URL, and portfolio URL |
| `modules/section_detector.py` | Detects available and missing resume sections using standard and alternative headings |
| `modules/skills_dataset.py` | Loads and validates the categorized local JSON skills dataset |
| `modules/skills_extractor.py` | Extracts canonical recognized skills from resume and job-description matching text using local dataset aliases |
| `modules/completeness_analyzer.py` | Calculates Resume Completeness Score from detected resume sections using weighted section checks |
| `modules/ats_analyzer.py` | Calculates Estimated ATS Compatibility Score |
| `modules/semantic_analyzer.py` | Calculates AI Semantic Similarity Score |
| `modules/score_calculator.py` | Calculates Skills Match Score, Overall Match Score, and stores matched and missing canonical job skills |
| `modules/analysis_pipeline.py` | Orchestrates the full resume-analysis workflow from extraction through suggestions |
| `modules/suggestion_generator.py` | Generates responsible, priority-sorted resume-improvement suggestions from analysis results |
| `modules/database.py` | Initializes SQLite storage and saves or fetches analysis report records |
| `modules/report_view_model.py` | Formats stored report summaries and shared dashboard score display helpers |
| `modules/report_generator.py` | Builds in-memory PDF analysis reports and download filenames |
| `modules/error_handler.py` | Centralizes user-facing error and warning messages for the Streamlit app |
| `modules/user_guidance.py` | Provides responsibility notes, guidance text, and disclaimer rendering helpers |

---

## Demonstration Folder

| File or Folder | Purpose |
|---|---|
| `demonstration/sample_job_description.txt` | Ready-to-paste job description for live project demonstration |

---

## Data Folder

| File or Folder | Purpose |
|---|---|
| `data/skills.json` | Stores categorized canonical skills and safe aliases for matching |
| `data/resume_analyzer.db` | SQLite database created locally when reports are saved |

The database file must not be created during Module 3.

---

## Reports Folder

| Folder | Purpose |
|---|---|
| `reports/generated_reports/` | Stores locally generated PDF reports |

Generated PDF files should not be committed to Git.

---

## Tests Folder

| File or Folder | Purpose |
|---|---|
| `tests/sample_resumes/` | Stores local resume samples for parser, validator, section, and skills-matching tests |
| `tests/sample_resume_factory.py` | Builds the required Module 24 sample resume files for automated and manual testing |
| `tests/test_file_validator.py` | Tests resume-upload and form-input validation |
| `tests/test_resume_parser.py` | Tests PDF and DOCX text extraction, unreadable documents, metadata, previews, and stream-position preservation |
| `tests/test_text_processor.py` | Tests whitespace cleanup, Unicode normalization, bullet formatting, matching text, technical terms, metrics, and previews |
| `tests/test_candidate_extractor.py` | Tests conservative candidate-name detection, contact extraction, URL classification, normalization, duplicate removal, and missing-value handling |
| `tests/test_section_detector.py` | Tests section aliases, contact detection, missing sections, false-positive prevention, and section metrics |
| `tests/test_skills_dataset.py` | Tests dataset structure, required categories, validation errors, and skill lookup |
| `tests/test_skills_extractor.py` | Tests aliases, multiword skills, technical terms, false-positive prevention, categories, empty inputs, and deterministic order |
| `tests/test_completeness_analyzer.py` | Tests weighted completeness scoring, section checks, missing-section deductions, and valid score range |
| `tests/test_score_calculator.py` | Tests full, partial, empty, and missing-requirement skills-match scenarios and score metrics |
| `tests/test_overall_score.py` | Tests weighted overall score calculation, rounding, validation, missing-skills handling, and weight totals |
| `tests/test_analysis_pipeline.py` | Tests end-to-end pipeline orchestration, nested results, score ranges, suggestions, and unreadable-file failures |
| `tests/test_ats_analyzer.py` | Tests estimated ATS checklist scoring, keyword points, readability, word count, achievements, and score boundaries |
| `tests/test_semantic_analyzer.py` | Tests local semantic similarity scoring, validation, clamping, encoding failures, and injected-model offline tests |
| `tests/test_suggestion_generator.py` | Tests rule-based suggestions, responsible skill wording, priority ordering, duplicate removal, limits, and fallback messaging |
| `tests/test_database.py` | Tests SQLite initialization, report save and fetch, JSON deserialization, ordering, and database error handling |
| `tests/test_previous_reports.py` | Tests Previous Reports summary formatting, empty history handling, missing values, and newest-first ordering |
| `tests/test_report_generator.py` | Tests PDF report generation, converters, empty lists, missing scores, and sanitized download filenames |
| `tests/test_error_handler.py` | Tests error classification, fallback messages, validation display helpers, and Streamlit error rendering |
| `tests/test_user_guidance.py` | Tests responsibility notes, missing-skills guidance text, and disclaimer rendering helpers |
| `tests/test_sample_resumes.py` | Tests required sample resume files, scenario coverage, extraction behavior, and skills matching |
| `tests/test_individual_modules.py` | Module 25 acceptance tests confirming each core component works separately |
| `tests/end_to_end_flow.py` | Simulates the Module 26 Analyze Resume user journey for automated end-to-end testing |
| `tests/test_end_to_end.py` | Module 26 end-to-end tests for validation, analysis, storage, and PDF verification |
| `tests/test_ui_cleanup.py` | Tests Module 27 dashboard score formatting and progress-bar helper behavior |
| `tests/test_demonstration.py` | Verifies Module 29 demonstration guide and sample demo inputs |
| `tests/test_submission_checklist.py` | Module 30 automated final submission verification tests |

Additional test files may be added in later modules.

---

## Scope Rule

During each development module:

1. Implement only the feature assigned to that module.
2. Test the implemented feature before continuing.
3. Avoid modifying unrelated modules.
4. Do not start future features early.
5. Keep the code understandable for a semester project.
