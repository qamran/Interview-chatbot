"""Developer section (shown in developer mode): compare system prompts."""

import time

import streamlit as st

from src import config
from src.interview import analyse_jd
from src.prompts import SYSTEM_PROMPTS
from src.ui import current_options, domain_label, handle_errors, label_func, tr


def _technique(name: str) -> str:
    return tr(f"technique.{name}")


def render() -> None:
    with st.container(border=True):
        st.subheader(tr("section.prompt_lab"), anchor=False)
        st.caption(tr("lab.caption"))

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
            disabled=not (selected and jd_text),
            key="lab_run",
        ):
            results = []
            progress = st.progress(0.0, text=tr("lab.running"))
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
                progress.progress(i / len(selected), text=tr("lab.progress", i=i, n=len(selected)))
            progress.empty()
            st.session_state.lab_results = results

        results = st.session_state.lab_results
        if not results:
            return
        cost_column = tr("dev.cost")
        st.dataframe(
            [
                {
                    tr("lab.col_technique"): _technique(r["name"]),
                    tr("dev.tokens"): r["tokens"],
                    cost_column: r["cost"],
                    tr("lab.col_seconds"): round(r["seconds"], 1),
                }
                for r in results
            ],
            hide_index=True,
            column_config={cost_column: st.column_config.NumberColumn(format="$%.5f")},
        )
        tabs = st.tabs([_technique(r["name"]) for r in results])
        for tab, result in zip(tabs, results):
            with tab:
                st.markdown(result["display"])
        st.caption(tr("lab.record"))
