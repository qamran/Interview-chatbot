import time

import streamlit as st

from src import config
from src.interview import analyse_jd
from src.prompts import SYSTEM_PROMPTS
from src.ui import current_options, handle_errors

st.caption(
    "Run the JD analysis with several system prompts on the same job description and compare "
    "quality, tokens, cost and speed. Each prompt is one paid API call."
)

prompt_names = list(SYSTEM_PROMPTS)
selected = st.pills(
    "Prompts to compare",
    prompt_names,
    selection_mode="multi",
    default=prompt_names,
    format_func=lambda name: SYSTEM_PROMPTS[name].technique,
)
jd_text = st.text_area(
    "Job description",
    value=st.session_state.jd_text,
    height=200,
    max_chars=config.MAX_JD_CHARS,
    help="Defaults to the job description from the Analyse job page.",
)
st.caption(
    f"Model: `{st.session_state.llm_settings.model}` · Field: **{st.session_state.domain}** "
    "· change on Dev settings / Home."
)

if st.button("Run comparison", type="primary", icon=":material/science:", disabled=not (selected and jd_text)):
    results = []
    progress = st.progress(0.0, text="Running prompts…")
    for i, name in enumerate(selected, 1):
        with handle_errors():
            started = time.perf_counter()
            turn = analyse_jd(
                jd_text, current_options(name), st.session_state.llm_settings, st.session_state.usage
            )
            results.append(
                {
                    "name": name,
                    "display": turn.display,
                    "tokens": turn.usage.get("total_tokens", 0),
                    "cost": turn.cost,
                    "seconds": time.perf_counter() - started,
                }
            )
        progress.progress(i / len(selected), text=f"Ran {i} of {len(selected)}")
    progress.empty()
    st.session_state.lab_results = results

results = st.session_state.lab_results
if results:
    st.dataframe(
        [
            {
                "Technique": SYSTEM_PROMPTS[r["name"]].technique,
                "Tokens": r["tokens"],
                "Cost (USD)": r["cost"],
                "Seconds": round(r["seconds"], 1),
            }
            for r in results
        ],
        hide_index=True,
        column_config={"Cost (USD)": st.column_config.NumberColumn(format="$%.5f")},
    )
    tabs = st.tabs([SYSTEM_PROMPTS[r["name"]].technique for r in results])
    for tab, result in zip(tabs, results):
        with tab:
            st.markdown(result["display"])
    st.caption("Record your conclusions in docs/prompt-experiments.md.")
