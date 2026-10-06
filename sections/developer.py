"""Sidebar: language picker, the extra security check (#43) and developer settings (Medium #9)."""

import streamlit as st

from src import config
from src.llm_client import LLMSettings
from src.pricing import get_model_pricing, per_million
from src.prompts import SYSTEM_PROMPTS
from src.ui import label_func, language_selector, tr


def _settings() -> None:
    current: LLMSettings = st.session_state.llm_settings
    prompt_names = list(SYSTEM_PROMPTS)

    st.caption(tr("dev.caption"))
    prompt_name = st.selectbox(
        tr("dev.technique"),
        prompt_names,
        index=prompt_names.index(st.session_state.prompt_name),
        format_func=label_func("technique."),
        key="dev_prompt",
    )
    st.caption(tr(f"technique_desc.{prompt_name}"))

    model = st.selectbox(
        tr("dev.model_header"),
        config.ALLOWED_MODELS,
        index=config.ALLOWED_MODELS.index(current.model),
        key="dev_model",
    )
    effort = st.selectbox(
        tr("dev.effort"),
        ["default", *config.REASONING_EFFORTS],
        index=["default", *config.REASONING_EFFORTS].index(current.reasoning_effort or "default"),
        format_func=lambda option, default=tr("dev.effort_default"): default if option == "default" else option,
        help=tr("dev.effort_help"),
        key="dev_effort",
    )
    max_tokens = st.number_input(
        tr("dev.max_tokens"),
        min_value=500,
        max_value=32000,
        value=current.max_tokens,
        step=500,
        help=tr("dev.max_tokens_help"),
        key="dev_max_tokens",
    )
    set_temperature = st.toggle(
        tr("dev.set_temp"),
        value=current.temperature is not None,
        help=tr("dev.set_temp_help"),
        key="dev_set_temp",
    )
    temperature = None
    if set_temperature:
        temperature = st.slider(
            tr("dev.temperature"), 0.0, 2.0, current.temperature or 1.0, 0.1, key="dev_temperature"
        )

    set_seed = st.toggle(
        tr("dev.set_seed"),
        value=current.seed is not None,
        help=tr("dev.set_seed_help"),
        key="dev_set_seed",
    )
    seed = None
    if set_seed:
        seed = st.number_input(
            tr("dev.seed"), min_value=0, max_value=2**31 - 1, value=current.seed or 42, step=1, key="dev_seed"
        )

    st.session_state.prompt_name = prompt_name
    st.session_state.llm_settings = LLMSettings(
        model=model,
        temperature=temperature,
        max_tokens=int(max_tokens),
        reasoning_effort=None if effort == "default" else effort,
        seed=None if seed is None else int(seed),
    )

    usage = st.session_state.usage
    st.subheader(tr("dev.usage"), anchor=False)
    st.metric(tr("dev.requests"), f"{usage['requests']} / {config.MAX_REQUESTS_PER_SESSION}")
    st.metric(tr("dev.tokens"), f"{usage['tokens']:,}")
    st.metric(tr("dev.cost"), f"${usage['cost']:.4f}")

    pricing = get_model_pricing(model)
    if pricing is None:
        st.caption(tr("dev.prices_unavailable"))
    else:
        st.caption(
            tr(
                "dev.prices",
                model=model,
                prompt=f"{per_million(pricing.prompt):.2f}",
                completion=f"{per_million(pricing.completion):.2f}",
            )
        )


def _guard_toggle() -> None:
    """#43: the extra security check is the user's choice, not a developer setting:
    it trades safety for speed, which matters to everyone using the app."""
    st.session_state.guard_enabled = st.toggle(
        tr("guard.toggle"),
        value=st.session_state.guard_enabled,
        help=tr("guard.help"),
        key="guard_toggle",
    )
    st.caption(tr("guard.on" if st.session_state.guard_enabled else "guard.off"))


def render() -> None:
    with st.sidebar:
        language_selector()
        _guard_toggle()
        st.divider()
        st.subheader(tr("dev.sidebar"), anchor=False)
        dev_mode = st.toggle(tr("dev.mode"), help=tr("dev.mode_help"), key="dev_mode")
        if dev_mode:
            _settings()
