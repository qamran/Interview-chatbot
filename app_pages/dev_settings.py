import streamlit as st

from src import config
from src.llm_client import LLMSettings
from src.prompts import SYSTEM_PROMPTS

st.caption("Developer options. Candidates don't need to change anything here.")

current: LLMSettings = st.session_state.llm_settings
prompt_names = list(SYSTEM_PROMPTS)

with st.container(border=True):
    st.subheader("System prompt", anchor=False)
    prompt_name = st.selectbox(
        "Prompt technique",
        prompt_names,
        index=prompt_names.index(st.session_state.prompt_name),
        format_func=lambda name: SYSTEM_PROMPTS[name].technique,
    )
    st.caption(SYSTEM_PROMPTS[prompt_name].description)

with st.container(border=True):
    st.subheader("Model", anchor=False)
    model = st.selectbox("Model", config.ALLOWED_MODELS, index=config.ALLOWED_MODELS.index(current.model))
    effort_options = ["default", *config.REASONING_EFFORTS]
    effort = st.segmented_control(
        "Reasoning effort",
        effort_options,
        default=current.reasoning_effort or "default",
        required=True,
        help="How much the model thinks before answering. Higher = better reasoning, slower, more tokens.",
    )
    max_tokens = st.number_input(
        "Max tokens",
        min_value=500,
        max_value=32000,
        value=current.max_tokens,
        step=500,
        help="Cap on output tokens. For reasoning models this includes hidden reasoning tokens.",
    )
    set_temperature = st.toggle(
        "Set temperature",
        value=current.temperature is not None,
        help="Off = model default. GPT-5 reasoning models may ignore temperature.",
    )
    temperature = None
    if set_temperature:
        temperature = st.slider("Temperature", 0.0, 2.0, current.temperature or 1.0, 0.1)

st.session_state.prompt_name = prompt_name
st.session_state.llm_settings = LLMSettings(
    model=model,
    temperature=temperature,
    max_tokens=int(max_tokens),
    reasoning_effort=None if effort == "default" else effort,
)

with st.container(border=True):
    st.subheader("Session usage", anchor=False)
    usage = st.session_state.usage
    with st.container(horizontal=True):
        st.metric("Requests", f"{usage['requests']} / {config.MAX_REQUESTS_PER_SESSION}", border=True)
        st.metric("Tokens", f"{usage['tokens']:,}", border=True)
        st.metric("Cost (USD)", f"${usage['cost']:.4f}", border=True)
