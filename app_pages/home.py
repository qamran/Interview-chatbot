import streamlit as st

from src import config
from src.ui import reset_interview

st.markdown(
    f"**{config.APP_TITLE}** helps you prepare for your next interview with AI. "
    "Paste a job description, get a tailored preparation plan, then practise in a mock interview "
    "with feedback on every answer."
)

with st.container(border=True):
    st.subheader("1. Choose your field", anchor=False)
    domain = st.selectbox(
        "Field",
        config.DOMAINS,
        index=config.DOMAINS.index(st.session_state.domain),
        help="Questions, examples and scoring are tuned to this field.",
    )
    if domain != st.session_state.domain:
        st.session_state.domain = domain
        reset_interview()

with st.container(border=True):
    st.subheader("2. How it works", anchor=False)
    st.markdown(
        "- :material/description: **Analyse job** — paste or upload a job description to get skills, "
        "likely questions, gaps to prepare and a step-by-step strategy.\n"
        "- :material/forum: **Mock interview** — answer technical and behavioural questions one at a time "
        "and get a score, strengths, improvements and a stronger answer.\n"
        "- At the end you get an overall summary and smart questions to ask your interviewer."
    )

if st.button("Get started", type="primary", icon=":material/arrow_forward:"):
    st.switch_page("app_pages/analyse_jd.py")
