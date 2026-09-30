import streamlit as st

from src import config
from src.interview import analyse_jd
from src.jd_loader import load_jd_file
from src.ui import current_options, handle_errors, reset_interview

st.caption(f"Field: **{st.session_state.domain}** · change it on the Home page.")

source = st.segmented_control(
    "Job description source", ["Paste text", "Upload file"], default="Paste text", required=True
)

jd_text = ""
if source == "Upload file":
    upload = st.file_uploader(
        "Job description file",
        type=config.ALLOWED_UPLOAD_TYPES,
        max_upload_size=config.MAX_UPLOAD_BYTES // (1024 * 1024),
        help="Text-based .txt, .pdf or .docx (scanned PDFs are not supported).",
    )
    if upload is not None:
        with handle_errors():
            jd_text = load_jd_file(upload.name, upload.getvalue())
            with st.expander("Extracted text"):
                st.text(jd_text[:3000] + ("…" if len(jd_text) > 3000 else ""))
else:
    jd_text = st.text_area(
        "Job description",
        value=st.session_state.jd_text,
        height=250,
        max_chars=config.MAX_JD_CHARS,
        placeholder="Paste the full job posting: role, responsibilities, requirements…",
    )

if st.button("Analyse job description", type="primary", icon=":material/auto_awesome:", disabled=not jd_text):
    with handle_errors(), st.spinner("Analysing the job description…"):
        turn = analyse_jd(
            jd_text, current_options(), st.session_state.llm_settings, st.session_state.usage
        )
        st.session_state.jd_text = jd_text
        st.session_state.jd_analysis = turn.display
        reset_interview()

if st.session_state.jd_analysis:
    with st.container(border=True):
        st.subheader("Your preparation plan", anchor=False)
        st.markdown(st.session_state.jd_analysis)
    if st.button("Start mock interview", type="primary", icon=":material/forum:"):
        st.switch_page("app_pages/mock_interview.py")
