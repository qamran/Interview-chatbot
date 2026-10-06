"""Streamlit helpers shared by all sections: session state, translation and error display."""

from collections.abc import Callable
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
    "answer_format": config.DEFAULT_ANSWER_FORMAT,  # #41: written or multiple choice
    "jd_text": "",
    "jd_analysis": "",
    "jd_analysis_parsed": None,  # the plan's JSON, drawn as cards (#34); None for free-text prompts
    "jd_analysis_language": config.DEFAULT_LANGUAGE,
    "jd_analysis_domain": config.DEFAULT_DOMAIN,   # field the plan was made for (#31)
    "jd_analysis_cost": None,   # {"cost", "usage", "guard"} of the analysis call (Medium #3, #37)
    "interview": [],            # history items: {"role", "content", "display"}
    "jd_index": None,           # rag.JDIndex of jd_text, built when the interview starts (Medium #6)
    "interview_finished": False,
    "lab_results": [],
    "lab_guard": None,          # guard_display() of the comparison's one guard check (#37)
    # Open/closed state of the collapsible page sections (#23); all start open.
    "section_field": True,
    "section_jd": True,
    "section_plan": True,
    "section_interview": True,
    "section_lab": True,
    "show_plan": False,         # set by a successful analysis: collapse 1 and 2, open 3 on the next run
    "busy_pending": False,      # #24: the blocking dialog still has to run its work
    "busy_error": None,         # #24: translated error shown in the blocking dialog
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
    if "guard_enabled" not in st.session_state:
        # Read here, not in DEFAULTS, so the config value at session start counts (#43).
        st.session_state.guard_enabled = config.GUARD_ENABLED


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
        answer_format=st.session_state.answer_format,
        guard_enabled=st.session_state.guard_enabled,
    )


def format_usd(cost: float) -> str:
    return "< $0.0001" if cost < 0.0001 else f"${cost:.4f}"


def guard_text(guard: dict) -> str:
    """#37: label None means the guard call failed and the text went through unchecked."""
    return tr("guard.safe") if guard.get("label") == "SAFE" else tr("guard.failed")


def cost_caption(cost: float | None, usage: dict | None, guard: dict | None = None) -> None:
    """Price of one response (Medium #3). Token details and the guard check
    (#37) only in developer mode; the guard's reason is the tooltip."""
    dev = st.session_state.get("dev_mode")
    parts = []
    if cost is not None:
        text = tr("cost.response", cost=format_usd(cost))
        if dev and usage:
            text += " · " + tr(
                "cost.tokens",
                prompt=f"{usage.get('prompt_tokens', 0):,}",
                completion=f"{usage.get('completion_tokens', 0):,}",
            )
            if usage.get("reasoning_tokens") is not None:
                text += " " + tr("cost.reasoning", reasoning=f"{usage['reasoning_tokens']:,}")
        parts.append(text)
    # Shown even without a price: a failed guard must be visible on its own.
    if dev and guard:
        parts.append(guard_text(guard))
    if parts:
        st.caption(" · ".join(parts), help=(guard or {}).get("reason") if dev else None)


def locked_section(label: str, hint: str) -> None:
    """A section that can't be used yet: greyed label, lock icon and a hint (#25)."""
    with st.container(border=True):
        st.markdown(f":material/lock: :gray[{label}]")
        st.caption(hint)


def apply_show_plan() -> None:
    """After a successful analysis: collapse sections 1 and 2, open 3 (#23).

    Expander state can only be changed before the expander is drawn, so the
    analysis sets `show_plan` and the next run applies it here, from app.py,
    before any section is drawn.
    """
    if st.session_state.show_plan:
        st.session_state.show_plan = False
        # Field and JD are done; keep the plan in view without scrolling.
        st.session_state.section_field = False
        st.session_state.section_jd = False
        st.session_state.section_plan = True


def section(label: str, state_key: str):
    """A collapsible page section (#23), open or closed as st.session_state[state_key] says.

    The app's own bool is the source of truth, so code can open or close a
    section (after an analysis) and a language switch doesn't reset it:
    Streamlit identifies an expander by its label as well, so a translated
    label would otherwise start a new, closed expander. The widget key includes
    the bool, so whenever the bool changes a fresh expander is drawn from it;
    the callback copies the user's clicks back into the bool.
    """
    widget_key = f"{state_key}_{int(st.session_state[state_key])}"

    def remember() -> None:
        st.session_state[state_key] = st.session_state[widget_key]

    return st.expander(label, expanded=st.session_state[state_key], key=widget_key, on_change=remember)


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
        key="language_select",
    )
    if selected != st.session_state.language:
        st.session_state.language = selected
        reset_interview()


def error_text(exc: Exception) -> str:
    """The friendly, translated message for an error (never a stack trace)."""
    if isinstance(exc, LocalizedError):
        return exc.translated(st.session_state.language)
    return tr("err.generic")


@contextmanager
def handle_errors():
    """Show friendly, translated messages instead of stack traces."""
    try:
        yield
    except Exception as exc:
        st.error(error_text(exc), icon=":material/error:")


def run_blocking(spinner_text: str, work: Callable[[], None]) -> None:
    """Run a paid LLM call in a modal dialog that blocks the page (#24).

    Any click during a Streamlit run reruns the script, which would cancel the
    call and lose its result. The non-dismissible dialog's backdrop covers the
    whole page until the call ends. On success the dialog closes (full rerun);
    on failure it shows the error and a Close button.
    """
    st.session_state.busy_pending = True
    st.session_state.busy_error = None

    @st.dialog(tr("busy.title"), dismissible=False)
    def busy() -> None:
        # A click inside a dialog reruns only this function, so the work runs
        # once per opening: Close must never repeat a failed (paid) call.
        if st.session_state.busy_pending:
            st.session_state.busy_pending = False
            try:
                with st.spinner(spinner_text, show_time=True):
                    work()
            except Exception as exc:
                st.session_state.busy_error = error_text(exc)
            else:
                st.rerun()
        if st.session_state.busy_error:
            st.error(st.session_state.busy_error, icon=":material/error:")
        if st.button(tr("busy.close"), key="busy_close"):
            st.session_state.busy_error = None
            st.rerun()

    busy()
