import streamlit as st

from src import config
from src.interview import answers_given, interview_turn
from src.prompts import INTERVIEW_LENGTH
from src.ui import current_options, domain_label, handle_errors, reset_interview, tr

if not st.session_state.jd_analysis:
    st.info(tr("interview.need_jd"), icon=":material/info:")
    if st.button(tr("interview.go_analyse"), type="primary", icon=":material/description:"):
        st.switch_page("app_pages/analyse_jd.py")
    st.stop()


def run_turn(answer: str | None = None) -> None:
    with handle_errors(), st.spinner(tr("interview.thinking")):
        history, turn = interview_turn(
            st.session_state.jd_analysis,
            st.session_state.interview,
            current_options(),
            st.session_state.llm_settings,
            st.session_state.usage,
            answer=answer,
        )
        st.session_state.interview = history
        st.session_state.interview_finished = turn.finished
        st.rerun()


history = st.session_state.interview
answered = answers_given(history)

with st.container(horizontal=True, vertical_alignment="center"):
    st.caption(
        tr(
            "interview.progress",
            field=domain_label(st.session_state.domain),
            n=min(answered + 1, INTERVIEW_LENGTH),
            total=INTERVIEW_LENGTH,
        )
    )
    if history and st.button(tr("interview.restart"), icon=":material/restart_alt:", type="tertiary"):
        reset_interview()
        st.rerun()

if not history:
    st.markdown(tr("interview.intro", total=INTERVIEW_LENGTH))
    if st.button(tr("interview.start"), type="primary", icon=":material/play_arrow:"):
        run_turn()
    st.stop()

for item in history:
    avatar = ":material/person:" if item["role"] == "user" else ":material/support_agent:"
    with st.chat_message(item["role"], avatar=avatar):
        st.markdown(item["display"])

if st.session_state.interview_finished:
    st.success(tr("interview.done"), icon=":material/check_circle:")
else:
    answer = st.chat_input(tr("interview.placeholder"), max_chars=config.MAX_INPUT_CHARS, submit_mode="disable")
    if answer:
        with st.chat_message("user", avatar=":material/person:"):
            st.markdown(answer)
        run_turn(answer)
