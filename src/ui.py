"""Streamlit helpers shared by all pages: session state and error display."""

from contextlib import contextmanager

import streamlit as st

from src import config
from src.interview import PrepOptions
from src.llm_client import LLMError, LLMSettings
from src.prompts import DEFAULT_PROMPT
from src.security import SecurityError, new_usage

DEFAULTS = {
    "domain": config.DEFAULT_DOMAIN,
    "prompt_name": DEFAULT_PROMPT,
    "difficulty": config.DEFAULT_DIFFICULTY,
    "persona": config.DEFAULT_PERSONA,
    "jd_text": "",
    "jd_analysis": "",
    "interview": [],            # history items: {"role", "content", "display"}
    "interview_finished": False,
    "lab_results": [],
}


def init_state() -> None:
    """Initialise per-user session state once (called from app.py)."""
    for key, value in DEFAULTS.items():
        if key not in st.session_state:
            st.session_state[key] = value.copy() if isinstance(value, list) else value
    if "llm_settings" not in st.session_state:
        st.session_state.llm_settings = LLMSettings()
    if "usage" not in st.session_state:
        st.session_state.usage = new_usage()


def current_options(prompt_name: str | None = None) -> PrepOptions:
    return PrepOptions(
        prompt_name=prompt_name or st.session_state.prompt_name,
        domain=st.session_state.domain,
        difficulty=st.session_state.difficulty,
        persona=st.session_state.persona,
    )


def reset_interview() -> None:
    st.session_state.interview = []
    st.session_state.interview_finished = False


@contextmanager
def handle_errors():
    """Show friendly messages instead of stack traces."""
    try:
        yield
    except (SecurityError, LLMError) as exc:
        st.error(str(exc), icon=":material/error:")
    except Exception:
        st.error("Something went wrong. Please try again.", icon=":material/error:")
