import streamlit as st

from src import config
from src.ui import label_func, reset_interview, tr

st.markdown(tr("home.intro", app=config.APP_TITLE))

with st.container(border=True):
    st.subheader(tr("home.choose_field"), anchor=False)
    domain = st.selectbox(
        tr("home.field"),
        config.DOMAINS,
        index=config.DOMAINS.index(st.session_state.domain),
        format_func=label_func("domain."),
        help=tr("home.field_help"),
    )
    if domain != st.session_state.domain:
        st.session_state.domain = domain
        reset_interview()

with st.container(border=True):
    st.subheader(tr("home.how"), anchor=False)
    st.markdown(tr("home.how_body"))

if st.button(tr("home.start"), type="primary", icon=":material/arrow_forward:"):
    st.switch_page("app_pages/analyse_jd.py")
