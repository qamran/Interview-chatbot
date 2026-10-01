"""Streamlit helpers shared by all pages: session state, translation and error display."""

from contextlib import contextmanager

import streamlit as st

from src import config
from src.i18n import LocalizedError, t
from src.interview import PrepOptions
from src.llm_client import LLMSettings
from src.prompts import DEFAULT_PROMPT
from src.security import new_usage

DEFAULTS = {
    "language": config.DEFAULT_LANGUAGE,
    "domain": config.DEFAULT_DOMAIN,
    "prompt_name": DEFAULT_PROMPT,
    "difficulty": config.DEFAULT_DIFFICULTY,
    "persona": config.DEFAULT_PERSONA,
    "jd_text": "",
    "jd_analysis": "",
    "jd_analysis_language": config.DEFAULT_LANGUAGE,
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


def tr(key: str, **params) -> str:
    """Translate a UI string into the selected language."""
    return t(key, st.session_state.get("language", config.DEFAULT_LANGUAGE), **params)


def label_func(prefix: str):
    """A widget format_func translating `prefix + option`.

    The language is captured now, because Streamlit may call format_func
    outside the script run.
    """
    lang = st.session_state.get("language", config.DEFAULT_LANGUAGE)
    return lambda option: t(f"{prefix}{option}", lang)


def domain_label(domain: str) -> str:
    return tr(f"domain.{domain}")


def current_options(prompt_name: str | None = None) -> PrepOptions:
    return PrepOptions(
        prompt_name=prompt_name or st.session_state.prompt_name,
        domain=st.session_state.domain,
        difficulty=st.session_state.difficulty,
        persona=st.session_state.persona,
        language=st.session_state.language,
    )


def reset_interview() -> None:
    st.session_state.interview = []
    st.session_state.interview_finished = False


def language_selector() -> None:
    """Global language picker. Changing language restarts a running interview."""
    codes = list(config.LANGUAGES)
    selected = st.selectbox(
        tr("language"),
        codes,
        index=codes.index(st.session_state.language),
        format_func=config.LANGUAGE_LABELS.get,
        label_visibility="collapsed",
        width=180,
    )
    if selected != st.session_state.language:
        st.session_state.language = selected
        reset_interview()


@contextmanager
def handle_errors():
    """Show friendly, translated messages instead of stack traces."""
    try:
        yield
    except LocalizedError as exc:
        st.error(exc.translated(st.session_state.language), icon=":material/error:")
    except Exception:
        st.error(tr("err.generic"), icon=":material/error:")
