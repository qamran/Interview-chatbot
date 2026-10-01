"""Developer section (shown in developer mode): compare system prompts or model settings."""

import time
from dataclasses import replace

import streamlit as st

from src import config
from src.interview import analyse_jd
from src.prompts import SYSTEM_PROMPTS
from src.ui import current_options, domain_label, handle_errors, label_func, tr

MODES = ["prompts", "settings"]


def _technique(name: str) -> str:
    return tr(f"technique.{name}")


def _prompt_runs() -> list[dict]:
    """Compare prompts: same settings, one run per selected system prompt."""
    prompt_names = list(SYSTEM_PROMPTS)
    selected = st.pills(
        tr("lab.prompts"),
        prompt_names,
        selection_mode="multi",
        default=prompt_names,
        format_func=label_func("technique."),
        key="lab_prompts",
        persist_state="session",
    )
    settings = st.session_state.llm_settings
    return [{"kind": "prompt", "value": name, "prompt_name": name, "settings": settings} for name in selected]


def _settings_runs() -> list[dict]:
    """Compare settings: same prompt, one run per reasoning effort (Easy #8).

    Only one variable changes between runs, so differences in tokens, cost,
    speed and quality come from the setting, not from the prompt.
    """
    prompt_names = list(SYSTEM_PROMPTS)
    prompt_name = st.selectbox(
        tr("lab.prompt"),
        prompt_names,
        index=prompt_names.index(st.session_state.prompt_name),
        format_func=label_func("technique."),
        key="lab_prompt",
        persist_state="session",
    )
    efforts = st.pills(
        tr("dev.effort"),
        config.REASONING_EFFORTS,
        selection_mode="multi",
        default=config.REASONING_EFFORTS,
        help=tr("dev.effort_help"),
        key="lab_efforts",
        persist_state="session",
    )
    base = st.session_state.llm_settings
    return [
        {
            "kind": "effort",
            "value": effort,
            "prompt_name": prompt_name,
            "settings": replace(base, reasoning_effort=effort),
        }
        # Keep the natural minimal → high order whatever the click order was.
        for effort in config.REASONING_EFFORTS
        if effort in efforts
    ]


def _run(runs: list[dict], jd_text: str) -> None:
    results = []
    progress = st.progress(0.0, text=tr("lab.running"))
    for i, run in enumerate(runs, 1):
        with handle_errors():
            started = time.perf_counter()
            turn = analyse_jd(
                jd_text, current_options(run["prompt_name"]), run["settings"], st.session_state.usage
            )
            results.append(
                {
                    "kind": run["kind"],
                    "value": run["value"],
                    "display": turn.display,
                    "tokens": turn.usage.get("total_tokens", 0),
                    "reasoning_tokens": turn.usage.get("reasoning_tokens"),
                    "cost": turn.cost,
                    "seconds": time.perf_counter() - started,
                }
            )
        progress.progress(i / len(runs), text=tr("lab.progress", i=i, n=len(runs)))
    progress.empty()
    st.session_state.lab_results = results


def _label(result: dict) -> str:
    return _technique(result["value"]) if result["kind"] == "prompt" else result["value"]


def _show_results(results: list[dict]) -> None:
    first_column = tr("lab.col_technique") if results[0]["kind"] == "prompt" else tr("dev.effort")
    cost_column = tr("dev.cost")
    st.dataframe(
        [
            {
                first_column: _label(r),
                tr("dev.tokens"): r["tokens"],
                tr("lab.col_reasoning"): r["reasoning_tokens"],
                cost_column: r["cost"],
                tr("lab.col_seconds"): round(r["seconds"], 1),
            }
            for r in results
        ],
        hide_index=True,
        column_config={cost_column: st.column_config.NumberColumn(format="$%.5f")},
    )
    tabs = st.tabs([_label(r) for r in results])
    for tab, result in zip(tabs, results):
        with tab:
            st.markdown(result["display"])
    st.caption(tr("lab.record"))


def render() -> None:
    with st.container(border=True):
        st.subheader(tr("section.prompt_lab"), anchor=False)
        mode = st.segmented_control(
            tr("lab.mode"),
            MODES,
            default=MODES[0],
            required=True,
            format_func=label_func("lab.mode."),
            key="lab_mode",
            persist_state="session",
        )
        st.caption(tr(f"lab.caption_{mode}"))
        runs = _prompt_runs() if mode == "prompts" else _settings_runs()

        if not st.session_state.get("lab_jd"):
            st.session_state.lab_jd = st.session_state.jd_text
        jd_text = st.text_area(
            tr("analyse.jd_label"),
            height=200,
            max_chars=config.MAX_JD_CHARS,
            help=tr("lab.jd_help"),
            key="lab_jd",
            persist_state="session",
        )
        st.caption(
            tr(
                "lab.settings_caption",
                model=st.session_state.llm_settings.model,
                field=domain_label(st.session_state.domain),
            )
        )

        if st.button(
            tr("lab.run"),
            type="primary",
            icon=":material/science:",
            disabled=not (runs and jd_text),
            key="lab_run",
        ):
            _run(runs, jd_text)

        if st.session_state.lab_results:
            _show_results(st.session_state.lab_results)
