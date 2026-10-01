"""Entry point: `uv run streamlit run app.py`."""

import streamlit as st

from src import config
from src.ui import init_state, language_selector, tr

st.set_page_config(page_title=config.APP_TITLE, page_icon=":material/work:", layout="centered")
init_state()

# Before navigation, so page titles below already use the new language.
with st.container(horizontal=True, horizontal_alignment="right"):
    language_selector()

page = st.navigation(
    {
        "": [
            st.Page("app_pages/home.py", title=tr("page.home"), icon=":material/home:", default=True),
            st.Page("app_pages/analyse_jd.py", title=tr("page.analyse"), icon=":material/description:"),
            st.Page("app_pages/mock_interview.py", title=tr("page.interview"), icon=":material/forum:"),
        ],
        tr("nav.developer"): [
            st.Page("app_pages/prompt_lab.py", title=tr("page.prompt_lab"), icon=":material/science:"),
            st.Page("app_pages/dev_settings.py", title=tr("page.dev_settings"), icon=":material/tune:"),
        ],
    },
    position="top",
)

st.title(page.title, anchor=False)
page.run()
