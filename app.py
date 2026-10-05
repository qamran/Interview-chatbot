"""Single-page app: `uv run streamlit run app.py`.

Sections render top to bottom; the sidebar holds the language picker and
developer settings.
"""

import streamlit as st

from sections import developer, field, interview, job, prompt_lab
from src import config
from src.ui import apply_show_plan, init_state, tr

st.set_page_config(page_title=config.APP_TITLE, page_icon=":material/work:", layout="centered")
init_state()
apply_show_plan()  # before any section is drawn

# Sidebar first, so a language change applies to everything below in this run.
developer.render()

st.title(config.APP_TITLE, anchor=False)
st.markdown(tr("home.intro", app=config.APP_TITLE))

field.render()
job.render()
interview.render()
if st.session_state.get("dev_mode"):
    prompt_lab.render()
