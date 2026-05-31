"""
Automated tests for user guidance and responsibility disclaimers.
"""

from unittest.mock import patch

from config import (
    AI_DISCLAIMER,
    ATS_DISCLAIMER,
    PRIVACY_NOTE,
    SKILLS_RESPONSIBILITY_NOTE,
)
from modules.user_guidance import (
    format_missing_skills_guidance,
    get_responsibility_notes,
    render_analyze_page_guidance,
    render_previous_reports_guidance,
    render_responsibility_notes,
    render_results_responsibility_notes,
    render_sidebar_guidance,
)


def test_responsibility_notes_contain_required_messages() -> None:
    notes = get_responsibility_notes()

    assert ATS_DISCLAIMER in notes
    assert AI_DISCLAIMER in notes
    assert SKILLS_RESPONSIBILITY_NOTE in notes
    assert PRIVACY_NOTE in notes
    assert len(notes) == 4


def test_missing_skills_guidance_uses_responsibility_note() -> None:
    guidance = format_missing_skills_guidance()

    assert "Review missing job-related skills." in guidance
    assert SKILLS_RESPONSIBILITY_NOTE in guidance


def test_render_responsibility_notes_uses_streamlit_widgets() -> None:
    with patch("modules.user_guidance.st.markdown") as mock_markdown, patch(
        "modules.user_guidance.st.warning"
    ) as mock_warning, patch("modules.user_guidance.st.info") as mock_info:
        render_responsibility_notes()

    mock_markdown.assert_called_once()
    assert mock_warning.call_count == 2
    assert mock_info.call_count == 2


def test_render_sidebar_guidance_uses_expander() -> None:
    with patch("modules.user_guidance.st.expander") as mock_expander:
        mock_expander.return_value.__enter__.return_value = object()
        render_sidebar_guidance()

    mock_expander.assert_called_once_with(
        "Guidance and Disclaimers",
        expanded=False,
    )


def test_render_analyze_page_guidance_shows_upload_guidance() -> None:
    with patch("modules.user_guidance.st.info") as mock_info:
        render_analyze_page_guidance()

    message = mock_info.call_args.args[0]
    assert "text-based PDF or DOCX" in message
    assert "guidance only" in message


def test_render_results_responsibility_notes_uses_expander() -> None:
    with patch("modules.user_guidance.st.expander") as mock_expander:
        mock_expander.return_value.__enter__.return_value = object()
        render_results_responsibility_notes()

    mock_expander.assert_called_once_with(
        "Important Notes and Responsible Use",
        expanded=False,
    )


def test_render_previous_reports_guidance_mentions_ai_disclaimer() -> None:
    with patch("modules.user_guidance.st.caption") as mock_caption:
        render_previous_reports_guidance()

    message = mock_caption.call_args.args[0]
    assert AI_DISCLAIMER in message
