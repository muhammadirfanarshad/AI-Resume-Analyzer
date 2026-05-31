"""
Main Streamlit application entry point.

Module 18 connects the analysis pipeline to a polished results dashboard.
Module 19 adds manual SQLite report saving.
Module 21 adds downloadable PDF report generation.
Module 22 adds central error handling.
Module 23 adds user guidance and responsibility disclaimers.
Module 27 completes UI cleanup and dashboard polish before submission.
"""

import streamlit as st

from config import (
    APP_SUBTITLE,
    APP_TITLE,
    ATS_DISCLAIMER,
    LAYOUT,
    NAVIGATION_OPTIONS,
    PAGE_ICON,
    PAGE_TITLE,
    SUPPORTED_RESUME_TYPES,
)
from modules.analysis_pipeline import ResumeAnalysisResult, analyze_resume
from modules.ats_analyzer import ATSAnalysis
from modules.candidate_extractor import CandidateInformation
from modules.completeness_analyzer import ResumeCompletenessAnalysis
from modules.database import (
    StoredAnalysisReport,
    fetch_analysis_report_by_id,
    fetch_analysis_reports,
    initialize_database,
    save_analysis_report,
)
from modules.error_handler import (
    display_app_error,
    display_app_warning,
    display_missing_report_error,
    display_unavailable_page_error,
    display_validation_result,
)
from modules.report_generator import (
    PDFReportData,
    create_pdf_report_data_from_analysis,
    create_pdf_report_data_from_stored_report,
    generate_pdf_report,
    sanitize_download_filename,
)
from modules.report_view_model import (
    MISSING_VALUE,
    build_report_selection_label,
    build_report_summary_rows,
    format_dashboard_score,
    format_item_list,
    format_optional_score,
    format_optional_text,
    score_to_progress_fraction,
)
from modules.file_validator import validate_analysis_inputs
from modules.score_calculator import SkillsMatchResult
from modules.suggestion_generator import SuggestionsResult
from modules.user_guidance import (
    format_missing_skills_guidance,
    render_analyze_page_guidance,
    render_previous_reports_guidance,
    render_responsibility_notes,
    render_results_responsibility_notes,
    render_sidebar_guidance,
)


SESSION_ANALYSIS_RESULT_KEY = "analysis_result"
SESSION_JOB_TITLE_KEY = "analysis_job_title"
SESSION_SAVED_REPORT_ID_KEY = "saved_report_id"


def render_sidebar() -> str:
    """
    Display sidebar navigation and return the selected page.
    """
    with st.sidebar:
        st.title("📄 AI Resume Analyzer")
        st.caption("Python Semester Project")

        selected_page = st.radio(
            "Navigation",
            NAVIGATION_OPTIONS,
            index=0,
        )

        st.divider()

        st.markdown("### Project Status")
        st.success(
            "Project features are connected and ready for final review."
        )

        render_sidebar_guidance()

    return selected_page


def render_home_page() -> None:
    """
    Display the project introduction page.
    """
    st.title(f"📄 {APP_TITLE}")
    st.subheader(APP_SUBTITLE)

    st.write(
        "Analyze a resume against a target job description and receive "
        "clear feedback about matching skills, resume completeness, "
        "ATS compatibility, and improvement opportunities."
    )

    st.markdown("## Main Features")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("### 📊 Multiple Scores")
        st.write(
            "View the Overall Match Score, Estimated ATS Compatibility "
            "Score, Skills Match Score, Resume Completeness Score, and "
            "AI Semantic Similarity Score."
        )

    with col2:
        st.markdown("### ✅ Skills Analysis")
        st.write(
            "Identify matched skills and missing job-related skills "
            "before applying for a position."
        )

    with col3:
        st.markdown("### 💡 Suggestions")
        st.write(
            "Receive practical recommendations to improve your resume "
            "without adding false skills or experience."
        )

    st.markdown("## How It Works")

    st.markdown(
        """
        1. Upload a resume in PDF or DOCX format.
        2. Enter the target job title.
        3. Paste the job description.
        4. Click **Analyze Resume**.
        5. Review scores, matched skills, missing skills, and suggestions.
        """
    )

    render_responsibility_notes()


def render_score_card(label: str, value: str) -> None:
    """
    Display one aligned score metric card.
    """
    st.metric(label, value)


def render_scores_dashboard(result: ResumeAnalysisResult) -> None:
    """
    Display the five-score dashboard and progress bars.
    """
    skills_match_result = result.skills_match_result
    overall_match_result = result.overall_match_result

    st.markdown("## Results Dashboard")

    st.markdown("## Score Summary")

    score_row_1 = st.columns(3)

    with score_row_1[0]:
        render_score_card(
            "Overall Match Score",
            format_dashboard_score(overall_match_result.score),
        )

    with score_row_1[1]:
        render_score_card(
            "Estimated ATS Compatibility Score",
            format_dashboard_score(result.ats_analysis.score, decimals=0),
        )

    with score_row_1[2]:
        render_score_card(
            "Skills Match Score",
            format_dashboard_score(
                skills_match_result.skills_match_score
            ),
        )

    score_row_2 = st.columns(2)

    with score_row_2[0]:
        render_score_card(
            "Resume Completeness Score",
            format_dashboard_score(
                result.completeness_analysis.score,
                decimals=0,
            ),
        )

    with score_row_2[1]:
        render_score_card(
            "AI Semantic Similarity Score",
            format_dashboard_score(result.semantic_analysis.score),
        )

    st.markdown("### Score Progress Bars")

    if overall_match_result.can_display_score:
        st.write("Overall Match Score")
        st.progress(
            score_to_progress_fraction(overall_match_result.score)
        )
        st.caption(
            "Overall Match Score combines job-skill matching, "
            "semantic relevance, estimated ATS compatibility, "
            "and resume completeness."
        )
    else:
        st.warning(overall_match_result.warning or "Not calculated")
        st.info("Please paste a more detailed job description.")

    st.write("Estimated ATS Compatibility Score")
    st.progress(score_to_progress_fraction(result.ats_analysis.score))
    st.caption(ATS_DISCLAIMER)

    st.write("Skills Match Score")
    if skills_match_result.skills_match_score is not None:
        st.progress(
            score_to_progress_fraction(
                skills_match_result.skills_match_score
            )
        )
    elif skills_match_result.warning:
        display_app_warning(skills_match_result.warning)
    else:
        st.info("Skills Match Score was not calculated.")

    st.write("Resume Completeness Score")
    st.progress(
        score_to_progress_fraction(result.completeness_analysis.score)
    )

    st.write("AI Semantic Similarity Score")
    st.progress(
        score_to_progress_fraction(result.semantic_analysis.score)
    )
    st.caption(
        "The semantic model runs locally after its initial download. "
        "No paid AI API is required."
    )

    if overall_match_result.can_display_score:
        st.markdown("### Overall Match Score Breakdown")

        component_labels = {
            "skills_match": "Skills Match Score",
            "semantic_similarity": "AI Semantic Similarity Score",
            "ats_compatibility": "Estimated ATS Compatibility Score",
            "resume_completeness": "Resume Completeness Score",
        }
        component_scores = {
            "skills_match": overall_match_result.skills_match_score,
            "semantic_similarity": (
                overall_match_result.semantic_similarity_score
            ),
            "ats_compatibility": (
                overall_match_result.ats_compatibility_score
            ),
            "resume_completeness": (
                overall_match_result.resume_completeness_score
            ),
        }

        for weight_key, weight_value in (
            overall_match_result.weights.items()
        ):
            component_score = component_scores[weight_key]
            weighted_points = round(
                float(component_score) * weight_value,
                2,
            )

            st.write(
                f"{component_labels[weight_key]}: "
                f"{format_dashboard_score(component_score)} × "
                f"{weight_value:.0%} = {weighted_points:.2f}"
            )


def render_candidate_information(
    candidate_information: CandidateInformation,
    job_title: str,
    source_name: str,
) -> None:
    """
    Display candidate and job context information.
    """
    st.markdown("### Candidate Information")

    st.write(f"**Target Job Title:** {job_title}")
    st.write(f"**Resume File:** `{source_name}`")

    candidate_col1, candidate_col2 = st.columns(2)

    with candidate_col1:
        st.write(
            "**Name:** "
            f"{candidate_information.display_value(candidate_information.name)}"
        )
        st.write(
            "**Email:** "
            f"{candidate_information.display_value(candidate_information.email)}"
        )
        st.write(
            "**Phone:** "
            f"{candidate_information.display_value(candidate_information.phone)}"
        )

    with candidate_col2:
        st.write(
            "**LinkedIn:** "
            f"{candidate_information.display_value(candidate_information.linkedin_url)}"
        )
        st.write(
            "**GitHub:** "
            f"{candidate_information.display_value(candidate_information.github_url)}"
        )
        st.write(
            "**Portfolio:** "
            f"{candidate_information.display_value(candidate_information.portfolio_url)}"
        )

    if candidate_information.has_contact_information:
        st.success("Basic candidate contact information detected.")
    else:
        st.warning(
            "No email address or phone number was detected in the resume."
        )


def render_skills_results(
    skills_match_result: SkillsMatchResult,
) -> None:
    """
    Display matched and missing job-related skills.
    """
    has_skills_score = skills_match_result.skills_match_score is not None

    if skills_match_result.warning:
        display_app_warning(skills_match_result.warning)

    if has_skills_score:
        metric_col1, metric_col2, metric_col3 = st.columns(3)

        with metric_col1:
            st.metric(
                "Required Skills",
                skills_match_result.required_count,
            )

        with metric_col2:
            st.metric(
                "Matched Skills",
                skills_match_result.matched_count,
            )

        with metric_col3:
            st.metric(
                "Missing Skills",
                skills_match_result.missing_count,
            )

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Matched Skills")

        if skills_match_result.matched_skills:
            for skill_name in skills_match_result.matched_skills:
                st.write(f"✓ {skill_name}")
        elif has_skills_score:
            st.info("No matched skills were found.")
        else:
            st.info("Skills match score was not calculated.")

    with col2:
        st.markdown("#### Missing Skills")

        if skills_match_result.missing_skills:
            for skill_name in skills_match_result.missing_skills:
                st.write(f"✗ {skill_name}")

            st.caption(format_missing_skills_guidance())
        elif has_skills_score:
            st.success(
                "All required job skills were found in the resume."
            )
        else:
            st.info("Missing job-related skills were not evaluated.")


def render_section_results(
    completeness_analysis: ResumeCompletenessAnalysis,
) -> None:
    """
    Display available and missing resume sections.
    """
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### Available Resume Sections")

        if completeness_analysis.available_sections:
            for section_name in completeness_analysis.available_sections:
                st.write(f"✓ {section_name}")
        else:
            st.info("No resume sections were detected.")

    with col2:
        st.markdown("#### Missing Resume Sections")

        if completeness_analysis.missing_sections:
            for section_name in completeness_analysis.missing_sections:
                st.write(f"✗ {section_name}")
        else:
            st.success("All standard resume sections were detected.")


def render_ats_results(ats_analysis: ATSAnalysis) -> None:
    """
    Display ATS checks and warnings.
    """
    st.markdown("### ATS Checks and Warnings")

    for warning_message in ats_analysis.warnings:
        st.warning(warning_message)

    for check in ats_analysis.checks:
        status_symbol = "✓" if check.passed else "✗"

        st.write(
            f"{status_symbol} {check.label}: "
            f"{check.earned_points}/{check.maximum_points}"
        )


def render_suggestions(suggestions_result: SuggestionsResult) -> None:
    """
    Display grouped improvement suggestions.
    """
    st.markdown("### Improvement Suggestions")

    if not suggestions_result.has_suggestions:
        st.success(
            "Your resume covers the main checks used by this educational "
            "analyzer. Review the report manually before applying."
        )
        return

    priority_groups = (
        ("High Priority", "high"),
        ("Medium Priority", "medium"),
        ("Low Priority", "low"),
    )

    for group_title, priority_value in priority_groups:
        grouped_suggestions = [
            suggestion
            for suggestion in suggestions_result.suggestions
            if suggestion.priority == priority_value
        ]

        if not grouped_suggestions:
            continue

        st.markdown(f"**{group_title}**")

        for suggestion in grouped_suggestions:
            st.write(f"- {suggestion.message}")


def render_text_previews(result: ResumeAnalysisResult) -> None:
    """
    Display expandable cleaned-text previews.
    """
    st.markdown("### Text Previews")

    with st.expander("Original Extracted Resume Text"):
        st.text_area(
            "Original Extracted Resume Text Preview",
            value=result.extraction_result.create_preview(),
            height=250,
            disabled=True,
            label_visibility="collapsed",
        )

    with st.expander("Cleaned Resume Text"):
        st.text_area(
            "Cleaned Resume Text Preview",
            value=result.processed_resume_text.create_display_preview(),
            height=250,
            disabled=True,
            label_visibility="collapsed",
        )

    with st.expander("Matching-Friendly Resume Text"):
        st.text_area(
            "Matching-Friendly Resume Text Preview",
            value=result.processed_resume_text.create_matching_preview(),
            height=250,
            disabled=True,
            label_visibility="collapsed",
        )

    with st.expander("Cleaned Job Description"):
        st.text_area(
            "Cleaned Job Description Preview",
            value=result.processed_job_description.create_display_preview(),
            height=200,
            disabled=True,
            label_visibility="collapsed",
        )


def render_results_dashboard(
    result: ResumeAnalysisResult,
    job_title: str,
) -> None:
    """
    Render the complete analysis dashboard.
    """
    render_scores_dashboard(result)
    st.divider()
    render_candidate_information(
        result.candidate_information,
        job_title,
        result.extraction_result.source_name,
    )
    st.divider()

    st.markdown("### Skills Analysis")
    render_skills_results(result.skills_match_result)
    st.divider()

    st.markdown("### Resume Sections")
    render_section_results(result.completeness_analysis)
    st.divider()

    render_ats_results(result.ats_analysis)
    st.divider()

    render_suggestions(result.suggestions_result)
    st.divider()

    render_text_previews(result)
    render_results_responsibility_notes()


def render_save_report_section(
    analysis_result: ResumeAnalysisResult,
    job_title: str,
) -> None:
    """
    Display the manual save-report action for the current analysis.
    """
    st.markdown("### Save Analysis Report")

    saved_report_id = st.session_state.get(SESSION_SAVED_REPORT_ID_KEY)

    if saved_report_id:
        st.success(
            "Analysis report saved successfully. "
            f"Report ID: {saved_report_id}"
        )
        return

    if st.button("Save Analysis Report"):
        try:
            report_id = save_analysis_report(
                job_title,
                analysis_result,
            )
        except Exception as error:
            display_app_error(error)
        else:
            st.session_state[SESSION_SAVED_REPORT_ID_KEY] = report_id
            st.success(
                "Analysis report saved successfully. "
                f"Report ID: {report_id}"
            )


def render_pdf_download_button(
    report_data: PDFReportData,
    *,
    button_key: str,
) -> None:
    """
    Display a download button for a generated PDF analysis report.
    """
    st.markdown("### Download PDF Report")

    try:
        pdf_bytes = generate_pdf_report(report_data)
        filename = sanitize_download_filename(report_data)
    except Exception as error:
        display_app_error(error)
        return

    st.download_button(
        label="Download PDF Report",
        data=pdf_bytes,
        file_name=filename,
        mime="application/pdf",
        key=button_key,
    )


def render_analyze_resume_page() -> None:
    """
    Display resume-analysis inputs and the results dashboard.
    """
    st.title("🔍 Analyze Resume")
    st.write(
        "Upload your resume, enter the target job information, and review "
        "the complete analysis dashboard."
    )

    st.markdown("## Resume and Job Details")

    render_analyze_page_guidance()

    uploaded_resume = st.file_uploader(
        "Upload Resume",
        type=SUPPORTED_RESUME_TYPES,
        help="Supported formats: PDF and DOCX. Maximum file size: 5 MB.",
    )

    job_title = st.text_input(
        "Target Job Title",
        placeholder="Example: Junior Python Developer",
    )

    job_description = st.text_area(
        "Paste Job Description",
        placeholder=(
            "Paste the complete job description here, including required "
            "skills, responsibilities, and qualifications."
        ),
        height=220,
    )

    analyze_clicked = st.button(
        "Analyze Resume",
        type="primary",
    )

    if analyze_clicked:
        validation_result = validate_analysis_inputs(
            uploaded_resume=uploaded_resume,
            job_title=job_title,
            job_description=job_description,
        )

        display_validation_result(validation_result)

        if validation_result.is_valid:
            # Streamlit progress widgets mirror the pipeline steps shown
            # during analysis so users can follow long-running work.
            progress_bar = st.progress(0.0)
            progress_message = st.empty()

            def update_progress(step_label: str, progress_value: float) -> None:
                progress_bar.progress(progress_value)
                progress_message.write(step_label)

            try:
                with st.status(
                    "Running resume analysis...",
                    expanded=True,
                ) as analysis_status:
                    analysis_result = analyze_resume(
                        uploaded_resume,
                        job_description,
                        progress_callback=update_progress,
                    )
                    analysis_status.update(
                        label="Analysis complete",
                        state="complete",
                    )
            except Exception as error:
                display_app_error(error)
            else:
                progress_bar.progress(1.0)
                progress_message.write("Analysis complete.")
                st.session_state[SESSION_ANALYSIS_RESULT_KEY] = (
                    analysis_result
                )
                st.session_state[SESSION_JOB_TITLE_KEY] = (
                    job_title.strip()
                )
                st.session_state[SESSION_SAVED_REPORT_ID_KEY] = None
                st.success("Resume analysis completed successfully.")

    analysis_result = st.session_state.get(SESSION_ANALYSIS_RESULT_KEY)
    stored_job_title = st.session_state.get(
        SESSION_JOB_TITLE_KEY,
        "",
    )

    if analysis_result is not None:
        st.divider()
        st.markdown("## Analysis Results")
        render_results_dashboard(
            analysis_result,
            stored_job_title,
        )

        st.divider()
        st.markdown("## Report Actions")
        render_save_report_section(
            analysis_result,
            stored_job_title,
        )

        try:
            report_data = create_pdf_report_data_from_analysis(
                analysis_result,
                stored_job_title,
            )
        except Exception as error:
            display_app_error(error)
        else:
            render_pdf_download_button(
                report_data,
                button_key="download_current_analysis_pdf",
            )

        st.caption(
            "Save the analysis to SQLite for later review on the "
            "Previous Reports page, or download a PDF copy now."
        )


def render_stored_report_scores(report: StoredAnalysisReport) -> None:
    """
    Display aligned score cards for one stored analysis report.
    """
    st.markdown("### Saved Report Scores")

    score_row_1 = st.columns(3)
    score_row_2 = st.columns(2)

    with score_row_1[0]:
        st.metric(
            "Overall Match Score",
            format_optional_score(report.overall_score),
        )

    with score_row_1[1]:
        st.metric(
            "Estimated ATS Compatibility Score",
            format_optional_score(report.ats_score, decimals=0),
        )

    with score_row_1[2]:
        st.metric(
            "Skills Match Score",
            format_optional_score(report.skills_score),
        )

    with score_row_2[0]:
        st.metric(
            "Resume Completeness Score",
            format_optional_score(
                report.completeness_score,
                decimals=0,
            ),
        )

    with score_row_2[1]:
        st.metric(
            "AI Semantic Similarity Score",
            format_optional_score(report.semantic_score),
        )


def render_stored_report_details(
    report: StoredAnalysisReport,
) -> None:
    """
    Display detailed information for one stored analysis report.
    """
    with st.expander("Report Details", expanded=True):
        st.write(
            f"**Candidate Name:** "
            f"{format_optional_text(report.candidate_name)}"
        )
        st.write(f"**Resume Filename:** {report.resume_filename}")
        st.write(f"**Job Title:** {report.job_title}")
        st.write(f"**Analysis Date:** {report.analysis_date}")

        detail_col1, detail_col2 = st.columns(2)

        with detail_col1:
            st.markdown("**Matched Skills**")

            for item in format_item_list(report.matched_skills):
                if item == MISSING_VALUE:
                    st.write(item)
                else:
                    st.write(f"✓ {item}")

            st.markdown("**Available Sections**")

            for item in format_item_list(report.available_sections):
                if item == MISSING_VALUE:
                    st.write(item)
                else:
                    st.write(f"✓ {item}")

            st.markdown("**ATS Warnings**")

            for item in format_item_list(report.ats_warnings):
                if item == MISSING_VALUE:
                    st.write(item)
                else:
                    st.warning(item)

        with detail_col2:
            st.markdown("**Missing Skills**")

            for item in format_item_list(report.missing_skills):
                if item == MISSING_VALUE:
                    st.write(item)
                else:
                    st.write(f"✗ {item}")

            st.markdown("**Missing Sections**")

            for item in format_item_list(report.missing_sections):
                if item == MISSING_VALUE:
                    st.write(item)
                else:
                    st.write(f"✗ {item}")

            st.markdown("**Suggestions**")

            for item in format_item_list(report.suggestions):
                if item == MISSING_VALUE:
                    st.write(item)
                else:
                    st.write(f"- {item}")


def render_previous_reports_page() -> None:
    """
    Display saved analysis reports from SQLite.
    """
    st.title("🕒 Previous Reports")
    st.write(
        "Review saved resume-analysis reports stored locally in SQLite."
    )

    render_previous_reports_guidance()

    try:
        initialize_database()
        reports = fetch_analysis_reports()
    except Exception as error:
        display_app_error(error)
        return

    if not reports:
        st.info(
            "No saved analysis reports were found. Save a report from "
            "the Analyze Resume page to build your history."
        )
        return

    st.markdown("## Saved Reports Summary")

    st.dataframe(
        build_report_summary_rows(reports),
        use_container_width=True,
        hide_index=True,
    )

    selection_options = {
        build_report_selection_label(report): report.id
        for report in reports
    }

    selected_label = st.selectbox(
        "Select a report to view details",
        list(selection_options.keys()),
    )

    selected_report_id = selection_options[selected_label]
    selected_report = fetch_analysis_report_by_id(selected_report_id)

    if selected_report is None:
        display_missing_report_error(selected_report_id)
        return

    st.markdown("## Selected Report Details")
    render_stored_report_scores(selected_report)
    st.divider()
    render_stored_report_details(selected_report)

    st.divider()
    st.markdown("## Report Actions")

    try:
        report_data = create_pdf_report_data_from_stored_report(
            selected_report,
        )
    except Exception as error:
        display_app_error(error)
    else:
        render_pdf_download_button(
            report_data,
            button_key=f"download_stored_report_pdf_{selected_report.id}",
        )


def render_about_page() -> None:
    """
    Display project explanation, technology stack, and disclaimers.
    """
    st.title("ℹ️ About Project")

    st.markdown("## Project Purpose")
    st.write(
        "This Python semester project helps students and job applicants "
        "review how closely their resume matches a specific job description."
    )

    st.markdown("## Planned Technology Stack")

    technology_stack = [
        {"Purpose": "Programming Language", "Technology": "Python"},
        {"Purpose": "Web Interface", "Technology": "Streamlit"},
        {"Purpose": "Local Database", "Technology": "SQLite"},
        {"Purpose": "PDF Text Extraction", "Technology": "pypdf"},
        {"Purpose": "DOCX Text Extraction", "Technology": "python-docx"},
        {"Purpose": "Local AI Matching", "Technology": "sentence-transformers"},
        {"Purpose": "Similarity Calculation", "Technology": "scikit-learn"},
        {"Purpose": "PDF Report Generation", "Technology": "ReportLab"},
    ]

    st.dataframe(
        technology_stack,
        use_container_width=True,
        hide_index=True,
    )

    render_responsibility_notes()

    st.markdown("## Current Limitations")
    st.markdown(
        """
        - Only English resumes will be supported initially.
        - Only PDF and DOCX resumes with selectable text will be supported.
        - Scanned-image resumes will not be supported in the first version.
        - The score will provide guidance only and will not represent a real hiring decision.
        """
    )


def main() -> None:
    """
    Configure Streamlit, initialize local storage, and render one page.

    Navigation is controlled through session-independent sidebar radio
    buttons so each page can stay focused on one user task.
    """
    st.set_page_config(
        page_title=PAGE_TITLE,
        page_icon=PAGE_ICON,
        layout=LAYOUT,
    )

    try:
        initialize_database()
    except Exception as error:
        display_app_error(error)

    selected_page = render_sidebar()

    if selected_page == "Home":
        render_home_page()
    elif selected_page == "Analyze Resume":
        render_analyze_resume_page()
    elif selected_page == "Previous Reports":
        render_previous_reports_page()
    elif selected_page == "About Project":
        render_about_page()
    else:
        display_unavailable_page_error()


if __name__ == "__main__":
    main()
