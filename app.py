"""Entry point: `uv run streamlit run app.py`."""

import streamlit as st

from src import config
from src.ui import init_state

st.set_page_config(page_title=config.APP_TITLE, page_icon=":material/work:", layout="centered")
init_state()

page = st.navigation(
    {
        "": [
            st.Page("app_pages/home.py", title="Home", icon=":material/home:", default=True),
            st.Page("app_pages/analyse_jd.py", title="Analyse job", icon=":material/description:"),
            st.Page("app_pages/mock_interview.py", title="Mock interview", icon=":material/forum:"),
        ],
        "Developer": [
            st.Page("app_pages/prompt_lab.py", title="Prompt lab", icon=":material/science:"),
            st.Page("app_pages/dev_settings.py", title="Dev settings", icon=":material/tune:"),
        ],
    },
    position="top",
)

st.title(page.title, anchor=False)
page.run()
