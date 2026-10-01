import streamlit as st

from src import config
from src.interview import analyse_jd
from src.jd_loader import load_jd_file
from src.ui import cost_caption, current_options, handle_errors, label_func, reset_interview, tr


def _run_analysis(text: str) -> None:
    with handle_errors(), st.spinner(tr("analyse.spinner")):
        turn = analyse_jd(text, current_options(), st.session_state.llm_settings, st.session_state.usage)
        st.session_state.jd_text = text
        st.session_state.jd_analysis = turn.display
        st.session_state.jd_analysis_language = st.session_state.language
        st.session_state.jd_analysis_cost = {"cost": turn.cost, "usage": turn.usage}
        reset_interview()


def render() -> None:
    with st.container(border=True):
        st.subheader(tr("section.jd"), anchor=False)

        # Stable keys keep inputs when labels change language; "session"
        # persistence keeps them while conditionally hidden.
        source = st.segmented_control(
            tr("analyse.source"),
            ["paste", "upload"],
            default="paste",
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
        return

    if st.session_state.jd_analysis_language != st.session_state.language:
        with st.container(horizontal=True, vertical_alignment="center"):
            st.warning(tr("analyse.stale"), icon=":material/translate:")
            if st.button(tr("analyse.reanalyse"), icon=":material/refresh:", key="reanalyse_button"):
                _run_analysis(st.session_state.jd_text)
                st.rerun()

    with st.container(border=True):
        st.subheader(tr("analyse.plan"), anchor=False)
        st.markdown(st.session_state.jd_analysis)
        if meta := st.session_state.jd_analysis_cost:
            cost_caption(meta["cost"], meta["usage"])
