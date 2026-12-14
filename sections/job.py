import streamlit as st

from src import config
from src.cards import jd_analysis_card
from src.interview import analyse_jd, prepare_jd
from src.jd_loader import load_jd_file
from src.ui import (
    cost_caption, current_options, domain_label, error_text, handle_errors, label_func, locked_section,
    reset_interview, run_blocking, section, tr,
)


def _jd_is_valid(text: str) -> bool:
    """Local checks only (no API call), so an invalid JD is reported inline, without a dialog."""
    try:
        prepare_jd(text)
    except Exception as exc:
        st.error(error_text(exc), icon=":material/error:")
        return False
    return True


def _run_analysis(text: str) -> None:
    if not _jd_is_valid(text):
        return

    def work() -> None:
        turn = analyse_jd(text, current_options(), st.session_state.llm_settings, st.session_state.usage)
        st.session_state.jd_text = text
        st.session_state.jd_analysis = turn.display
        st.session_state.jd_analysis_parsed = turn.parsed if isinstance(turn.parsed, dict) and not turn.blocked else None
        st.session_state.jd_analysis_language = st.session_state.language
        st.session_state.jd_analysis_domain = st.session_state.domain
        st.session_state.jd_analysis_cost = {"cost": turn.cost, "usage": turn.usage, "guard": turn.guard}
        reset_interview()
        st.session_state.show_plan = True

    # The page is blocked until the call ends, so a click can't cancel it (#24).
    run_blocking(tr("analyse.spinner"), work)


def render() -> None:
    with section(tr("section.jd"), "section_jd"):

        # Stable keys keep inputs when labels change language; "session"
        # persistence keeps them while conditionally hidden.
        source = st.segmented_control(
            tr("analyse.source"),
            config.JD_SOURCES,
            default=config.DEFAULT_JD_SOURCE,
            required=True,
            format_func=label_func("analyse."),
            key="jd_source",
            persist_state="session",
        )

        jd_text = ""
        if source == "upload":
            upload = st.file_uploader(
                tr("analyse.file_label"),
                type=config.ALLOWED_UPLOAD_TYPES,
                max_upload_size=config.MAX_UPLOAD_BYTES // (1024 * 1024),
                help=tr("analyse.file_help"),
                key="jd_file",
            )
            if upload is not None:
                with handle_errors():
                    jd_text = load_jd_file(upload.name, upload.getvalue())
                    with st.expander(tr("analyse.extracted")):
                        st.text(jd_text[:3000] + ("…" if len(jd_text) > 3000 else ""))
        elif source == "sample":
            # Follows the field from section 1; read-only, so it is analysed exactly as shown.
            jd_text = config.SAMPLE_JDS[st.session_state.domain]
            with st.expander(tr("analyse.sample_preview", field=domain_label(st.session_state.domain)), expanded=True):
                st.text(jd_text)
        else:
            if "jd_draft" not in st.session_state:
                st.session_state.jd_draft = st.session_state.jd_text
            jd_text = st.text_area(
                tr("analyse.jd_label"),
                height=250,
                max_chars=config.MAX_JD_CHARS,
                placeholder=tr("analyse.jd_placeholder"),
                key="jd_draft",
                persist_state="session",
            )

        if st.button(
            tr("analyse.button"),
            type="primary",
            icon=":material/auto_awesome:",
            disabled=not jd_text,
            key="analyse_button",
        ):
            _run_analysis(jd_text)

    if not st.session_state.jd_analysis:
        locked_section(tr("analyse.plan"), tr("analyse.plan_locked"))
        return

    # The plan was made for another language or field: offer one re-analysis for both.
    notices = []
    if st.session_state.jd_analysis_language != st.session_state.language:
        notices.append(tr("analyse.stale"))
    if st.session_state.jd_analysis_domain != st.session_state.domain:
        notices.append(tr("analyse.stale_field", field=domain_label(st.session_state.jd_analysis_domain)))
    if notices:
        with st.container(horizontal=True, vertical_alignment="center"):
            st.warning(" ".join(notices), icon=":material/refresh:")
            if st.button(tr("analyse.reanalyse"), icon=":material/refresh:", key="reanalyse_button"):
                _run_analysis(st.session_state.jd_text)

    with section(tr("analyse.plan"), "section_plan"):
        if st.session_state.jd_analysis_parsed:
            jd_analysis_card(st.session_state.jd_analysis_parsed)
        else:
            st.markdown(st.session_state.jd_analysis)
        if meta := st.session_state.jd_analysis_cost:
            cost_caption(meta["cost"], meta["usage"], meta.get("guard"))
