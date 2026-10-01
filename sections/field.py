import streamlit as st

from src import config
from src.ui import label_func, reset_interview, tr


def render() -> None:
    with st.container(border=True):
        st.subheader(tr("home.choose_field"), anchor=False)
        domain = st.selectbox(
            tr("home.field"),
            config.DOMAINS,
            index=config.DOMAINS.index(st.session_state.domain),
            format_func=label_func("domain."),
            help=tr("home.field_help"),
            key="domain_select",
        )
        if domain != st.session_state.domain:
            st.session_state.domain = domain
            reset_interview()
