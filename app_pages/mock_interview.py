import streamlit as st

from src import config
from src.interview import answers_given, interview_turn
from src.prompts import INTERVIEW_LENGTH
from src.ui import current_options, handle_errors, reset_interview

if not st.session_state.jd_analysis:
    st.info("Analyse a job description first, so the interview is tailored to the role.", icon=":material/info:")
    if st.button("Analyse a job", type="primary", icon=":material/description:"):
        st.switch_page("app_pages/analyse_jd.py")
    st.stop()


def run_turn(answer: str | None = None) -> None:
    with handle_errors(), st.spinner("The interviewer is thinking…"):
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
        f"Field: **{st.session_state.domain}** · "
        f"Question {min(answered + 1, INTERVIEW_LENGTH)} of {INTERVIEW_LENGTH}"
    )
    if history and st.button("Restart", icon=":material/restart_alt:", type="tertiary"):
        reset_interview()
        st.rerun()

if not history:
    st.markdown(
        f"You'll get **{INTERVIEW_LENGTH} questions** mixing technical and behavioural (STAR) questions. "
        "After each answer you get a score and feedback. Answer as you would in a real interview."
    )
    if st.button("Start interview", type="primary", icon=":material/play_arrow:"):
        run_turn()
    st.stop()

for item in history:
    avatar = ":material/person:" if item["role"] == "user" else ":material/support_agent:"
    with st.chat_message(item["role"], avatar=avatar):
        st.markdown(item["display"])

if st.session_state.interview_finished:
    st.success("Interview complete. Review your feedback above, or restart to practise again.", icon=":material/check_circle:")
else:
    answer = st.chat_input("Type your answer…", max_chars=config.MAX_INPUT_CHARS, submit_mode="disable")
    if answer:
        with st.chat_message("user", avatar=":material/person:"):
            st.markdown(answer)
        run_turn(answer)
