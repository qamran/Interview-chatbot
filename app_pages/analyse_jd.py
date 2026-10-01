import streamlit as st

from src import config
from src.interview import analyse_jd
from src.jd_loader import load_jd_file
from src.ui import current_options, domain_label, handle_errors, label_func, reset_interview, tr

st.caption(tr("common.field_caption", field=domain_label(st.session_state.domain)))

source = st.segmented_control(
    tr("analyse.source"),
    ["paste", "upload"],
    default="paste",
    required=True,
    format_func=label_func("analyse."),
)

jd_text = ""
if source == "upload":
    upload = st.file_uploader(
        tr("analyse.file_label"),
        type=config.ALLOWED_UPLOAD_TYPES,
        max_upload_size=config.MAX_UPLOAD_BYTES // (1024 * 1024),
        help=tr("analyse.file_help"),
    )
    if upload is not None:
        with handle_errors():
            jd_text = load_jd_file(upload.name, upload.getvalue())
            with st.expander(tr("analyse.extracted")):
                st.text(jd_text[:3000] + ("…" if len(jd_text) > 3000 else ""))
else:
    jd_text = st.text_area(
        tr("analyse.jd_label"),
        value=st.session_state.jd_text,
        height=250,
        max_chars=config.MAX_JD_CHARS,
        placeholder=tr("analyse.jd_placeholder"),
    )

if st.button(tr("analyse.button"), type="primary", icon=":material/auto_awesome:", disabled=not jd_text):
    with handle_errors(), st.spinner(tr("analyse.spinner")):
        turn = analyse_jd(
            jd_text, current_options(), st.session_state.llm_settings, st.session_state.usage
        )
        st.session_state.jd_text = jd_text
        st.session_state.jd_analysis = turn.display
        reset_interview()

if st.session_state.jd_analysis:
    with st.container(border=True):
        st.subheader(tr("analyse.plan"), anchor=False)
        st.markdown(st.session_state.jd_analysis)
    if st.button(tr("analyse.start_interview"), type="primary", icon=":material/forum:"):
        st.switch_page("app_pages/mock_interview.py")
