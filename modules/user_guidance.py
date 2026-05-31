"""
User guidance and responsibility disclaimers for the Streamlit app.

Module 23 makes project messaging clear and responsible.
"""

from __future__ import annotations

import streamlit as st

from config import (
    AI_DISCLAIMER,
    ATS_DISCLAIMER,
    PRIVACY_NOTE,
    SKILLS_RESPONSIBILITY_NOTE,
)


def get_responsibility_notes() -> tuple[str, ...]:
    """
    Return the standard responsibility notes shown across the app.
    """
    return (
        ATS_DISCLAIMER,
        AI_DISCLAIMER,
        SKILLS_RESPONSIBILITY_NOTE,
        PRIVACY_NOTE,
    )


def format_missing_skills_guidance() -> str:
    """
    Return guidance text for missing job-related skills.
    """
    return (
        "Review missing job-related skills. "
        f"{SKILLS_RESPONSIBILITY_NOTE}"
    )


def render_responsibility_notes() -> None:
    """
    Display the full responsibility and privacy notes section.
    """
    st.markdown("## Important Notes")
    st.warning(ATS_DISCLAIMER)
    st.warning(AI_DISCLAIMER)
    st.info(SKILLS_RESPONSIBILITY_NOTE)
    st.info(PRIVACY_NOTE)


def render_sidebar_guidance() -> None:
    """
    Display compact guidance and disclaimers in the sidebar.
    """
    with st.expander("Guidance and Disclaimers", expanded=False):
        for note in get_responsibility_notes():
            st.caption(note)


def render_analyze_page_guidance() -> None:
    """
    Display guidance before the user starts a resume analysis.
    """
    st.info(
        "Upload a text-based PDF or DOCX resume with selectable text. "
        "Analysis results provide guidance only and do not represent "
        "a hiring decision."
    )


def render_results_responsibility_notes() -> None:
    """
    Display responsibility notes after analysis results.
    """
    with st.expander("Important Notes and Responsible Use", expanded=False):
        st.warning(ATS_DISCLAIMER)
        st.warning(AI_DISCLAIMER)
        st.info(SKILLS_RESPONSIBILITY_NOTE)
        st.info(PRIVACY_NOTE)


def render_previous_reports_guidance() -> None:
    """
    Display guidance for reviewing stored analysis reports.
    """
    st.caption(
        "Saved reports provide historical guidance only. "
        f"{AI_DISCLAIMER}"
    )
