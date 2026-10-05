import streamlit as st

from src import config
from src.ui import label_func, reset_interview, section, tr


def render() -> None:
    with section(tr("home.choose_field"), "section_field"):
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
