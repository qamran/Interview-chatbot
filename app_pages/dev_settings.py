import streamlit as st

from src import config
from src.llm_client import LLMSettings
from src.prompts import SYSTEM_PROMPTS
from src.ui import label_func, tr

st.caption(tr("dev.caption"))

current: LLMSettings = st.session_state.llm_settings
prompt_names = list(SYSTEM_PROMPTS)

with st.container(border=True):
    st.subheader(tr("dev.system_prompt"), anchor=False)
    prompt_name = st.selectbox(
        tr("dev.technique"),
        prompt_names,
        index=prompt_names.index(st.session_state.prompt_name),
        format_func=label_func("technique."),
    )
    st.caption(tr(f"technique_desc.{prompt_name}"))

with st.container(border=True):
    st.subheader(tr("dev.model_header"), anchor=False)
    model = st.selectbox(
        tr("dev.model_header"), config.ALLOWED_MODELS, index=config.ALLOWED_MODELS.index(current.model)
    )
    effort_options = ["default", *config.REASONING_EFFORTS]
    effort = st.segmented_control(
        tr("dev.effort"),
        effort_options,
        default=current.reasoning_effort or "default",
        required=True,
        format_func=lambda option, default=tr("dev.effort_default"): default if option == "default" else option,
        help=tr("dev.effort_help"),
    )
    max_tokens = st.number_input(
        tr("dev.max_tokens"),
        min_value=500,
        max_value=32000,
        value=current.max_tokens,
        step=500,
        help=tr("dev.max_tokens_help"),
    )
    set_temperature = st.toggle(
        tr("dev.set_temp"),
        value=current.temperature is not None,
        help=tr("dev.set_temp_help"),
    )
    temperature = None
    if set_temperature:
        temperature = st.slider(tr("dev.temperature"), 0.0, 2.0, current.temperature or 1.0, 0.1)

st.session_state.prompt_name = prompt_name
st.session_state.llm_settings = LLMSettings(
    model=model,
    temperature=temperature,
    max_tokens=int(max_tokens),
    reasoning_effort=None if effort == "default" else effort,
)

with st.container(border=True):
    st.subheader(tr("dev.usage"), anchor=False)
    usage = st.session_state.usage
    with st.container(horizontal=True):
        st.metric(tr("dev.requests"), f"{usage['requests']} / {config.MAX_REQUESTS_PER_SESSION}", border=True)
        st.metric(tr("dev.tokens"), f"{usage['tokens']:,}", border=True)
        st.metric(tr("dev.cost"), f"${usage['cost']:.4f}", border=True)
