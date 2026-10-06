"""Developer section (shown in developer mode): compare system prompts or model settings."""

import time
from dataclasses import replace

import streamlit as st

from src import config
from src.interview import (
    analyse_jd,
    analysis_system_prompt,
    guard_display,
    guard_input,
    judge_output,
    judge_system_prompt,
    lab_call_count,
    lab_runs,
    prepare_jd,
    prompt_size,
    run_seed,
    summarise_runs,
)
from src.prompts import SYSTEM_PROMPTS
from src.schemas import judge_scores
from src.ui import current_options, domain_label, guard_text, handle_errors, label_func, section, tr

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


def _show_system_prompts(runs: list[dict], judge: bool) -> None:
    """#39: the exact system messages the comparison will send, built by the same
    functions as the real calls, for the current field, style and language."""
    names = list(dict.fromkeys(run["prompt_name"] for run in runs))
    if not names:
        return
    prompts = [(_technique(name), analysis_system_prompt(current_options(name))) for name in names]
    if judge:
        prompts.append((tr("lab.judge_tab"), judge_system_prompt(current_options())))
    with st.expander(tr("lab.system_prompts")):
        st.caption(tr("lab.system_prompts_caption"))
        for tab, (_, text) in zip(st.tabs([label for label, _ in prompts]), prompts):
            with tab:
                words, tokens = prompt_size(text)
                st.caption(tr("lab.prompt_size", words=f"{words:,}", tokens=f"{tokens:,}"))
                st.code(text, language=None, wrap_lines=True)


def _run_once(run: dict, index: int, jd_text: str, judge: bool, step) -> dict | None:
    """One analysis, then (optionally) one judge call on what the user would see."""
    record = None
    options = current_options(run["prompt_name"])
    settings = replace(run["settings"], seed=run_seed(run["settings"].seed, index))
    with handle_errors():
        started = time.perf_counter()
        turn = analyse_jd(jd_text, options, settings, st.session_state.usage, guard=False)
        record = {
            "display": turn.display,
            "tokens": turn.usage.get("total_tokens", 0),
            "reasoning_tokens": turn.usage.get("reasoning_tokens"),
            "cost": turn.cost,
            "seconds": time.perf_counter() - started,
            "blocked": turn.blocked,
            "scores": None,
            "judge_display": None,
            "judge_cost": None,
        }
    step()
    if not judge:
        return record
    # A failed or blocked analysis has nothing worth scoring.
    if record and not record["blocked"]:
        with handle_errors():
            verdict = judge_output(jd_text, record["display"], options, settings, st.session_state.usage)
            record["judge_cost"] = verdict.cost
            record["judge_display"] = verdict.display
            if verdict.parsed is not None:
                record["scores"] = judge_scores(verdict.parsed)
    step()
    return record


def _run(runs: list[dict], jd_text: str, n_runs: int, judge: bool) -> None:
    results = []
    guard = st.session_state.guard_enabled
    total = lab_call_count(len(runs), n_runs, judge, guard)
    done = 0
    progress = st.progress(0.0, text=tr("lab.running"))

    def step() -> None:
        nonlocal done
        done += 1
        progress.progress(done / total, text=tr("lab.progress", i=done, n=total))

    # Every run uses the same JD, so the guard checks it once, not once per run (#36).
    st.session_state.lab_guard = None
    if guard:
        guarded = False
        with handle_errors():
            verdict = guard_input(prepare_jd(jd_text), "job_description", st.session_state.usage, enabled=True)
            st.session_state.lab_guard = guard_display(verdict)
            guarded = True
        step()
        if not guarded:
            progress.empty()
            return

    for run in runs:
        records = [r for r in (_run_once(run, i, jd_text, judge, step) for i in range(n_runs)) if r]
        if records:
            results.append({"kind": run["kind"], "value": run["value"], "runs": records})
    progress.empty()
    st.session_state.lab_results = results


def _label(result: dict) -> str:
    return _technique(result["value"]) if result["kind"] == "prompt" else result["value"]


def _show_results(results: list[dict]) -> None:
    first_column = tr("lab.col_technique") if results[0]["kind"] == "prompt" else tr("dev.effort")
    cost_column, judge_cost_column = tr("dev.cost"), tr("lab.col_judge_cost")
    summaries = [summarise_runs(r["runs"]) for r in results]
    judged = any(s["judged"] for s in summaries)
    criteria = {name: tr(f"judge.{name}") for name in config.JUDGE_CRITERIA}

    rows = []
    for result, summary in zip(results, summaries):
        row = {
            first_column: _label(result),
            tr("lab.col_runs"): summary["runs"],
            tr("dev.tokens"): summary["tokens"],
            tr("lab.col_reasoning"): summary["reasoning_tokens"],
            cost_column: summary["cost"],
            tr("lab.col_seconds"): summary["seconds"],
        }
        if judged:
            row |= {label: summary["scores"].get(name) for name, label in criteria.items()}
            row[judge_cost_column] = summary["judge_cost"]
        rows.append(row)

    one_decimal = st.column_config.NumberColumn(format="%.1f")
    st.dataframe(
        rows,
        hide_index=True,
        column_config={
            tr("dev.tokens"): st.column_config.NumberColumn(format="%.0f"),
            tr("lab.col_reasoning"): st.column_config.NumberColumn(format="%.0f"),
            cost_column: st.column_config.NumberColumn(format="$%.5f"),
            tr("lab.col_seconds"): one_decimal,
            judge_cost_column: st.column_config.NumberColumn(format="$%.5f"),
            **{label: one_decimal for label in criteria.values()},
        },
    )
    if any(s["runs"] > 1 for s in summaries):
        st.caption(tr("lab.averages"))
    if judged:
        st.caption(tr("lab.judge_caption", model=config.JUDGE_MODEL))

    tabs = st.tabs([_label(r) for r in results])
    for tab, result in zip(tabs, results):
        with tab:
            for i, record in enumerate(result["runs"], 1):
                with st.expander(tr("lab.run_n", i=i), expanded=i == 1):
                    if record["judge_display"]:
                        with st.container(border=True):
                            st.markdown(f"**{tr('lab.judge_title')}**")
                            st.markdown(record["judge_display"])
                    st.markdown(record["display"])
    st.caption(tr("lab.record"))


def render() -> None:
    with section(tr("section.prompt_lab"), "section_lab"):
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

        # Hard #5: LLM-as-a-judge, averaged over several runs.
        judge_col, runs_col = st.columns(2, vertical_alignment="center")
        with judge_col:
            judge = st.toggle(
                tr("lab.judge"),
                help=tr("lab.judge_help", model=config.JUDGE_MODEL),
                key="lab_judge",
                persist_state="session",
            )
        with runs_col:
            n_runs = lab_runs(
                st.number_input(
                    tr("lab.runs"),
                    min_value=1,
                    max_value=config.LAB_MAX_RUNS,
                    value=1,
                    step=1,
                    help=tr("lab.runs_help"),
                    key="lab_runs",
                    persist_state="session",
                )
            )

        _show_system_prompts(runs, judge)

        calls = lab_call_count(len(runs), n_runs, judge, st.session_state.guard_enabled)
        left = config.MAX_REQUESTS_PER_SESSION - st.session_state.usage.get("requests", 0)
        over_limit = calls > left
        if over_limit:
            st.warning(tr("lab.over_limit", n=calls, left=max(left, 0)), icon=":material/warning:")
        elif runs:
            st.caption(tr("lab.calls", n=calls))

        if st.button(
            tr("lab.run"),
            type="primary",
            icon=":material/science:",
            disabled=not (runs and jd_text) or over_limit,
            key="lab_run",
        ):
            _run(runs, jd_text, n_runs, judge)

        if st.session_state.lab_results:
            if guard := st.session_state.lab_guard:
                st.caption(guard_text(guard), help=guard.get("reason"))
            _show_results(st.session_state.lab_results)
