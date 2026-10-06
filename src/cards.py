"""Streamlit cards for the structured JSON outputs (#34).

The JSON prompts return data, so the app decides the layout: the interview
(one bordered box per question) and the preparation plan are drawn with
native elements (badges, columns, bordered containers, an expander) instead
of one block of Markdown.
Free-text prompts have no JSON and keep their Markdown.
"""

from collections.abc import Callable
from typing import Any

import streamlit as st

from src.interview import SKIP_CHOICE, best_option
from src.schemas import clean_step, option_letter, score_color
from src.ui import tr


def _plain(text: Any) -> str:
    # Model text goes into Markdown badges and labels; brackets would end a badge early.
    return str(text).replace("[", "(").replace("]", ")")


def _bullet_list(items: list[str]) -> None:
    st.markdown("\n".join(f"- {item}" for item in items) if items else "—")


def _box(title: str, icon: str, items: list[str], color: str = "blue") -> None:
    with st.container(border=True):
        st.markdown(f":{color}[{icon}] **{title}**")
        _bullet_list(items)


def _feedback(feedback: dict[str, Any]) -> None:
    score = feedback.get("score")
    with st.container(horizontal=True, vertical_alignment="center"):
        st.markdown(f"**{tr('card.feedback')}**")
        st.badge(f"{score}/10", color=score_color(score), icon=":material/grade:")
    left, right = st.columns(2)
    with left:
        _box(tr("md.strengths"), ":material/thumb_up:", feedback.get("strengths", []), "green")
    with right:
        _box(tr("md.improvements"), ":material/build:", feedback.get("improvements", []), "orange")
    if feedback.get("better_answer"):
        with st.expander(tr("md.better_answer"), icon=":material/lightbulb:"):
            st.markdown(feedback["better_answer"])


def _option_row(index: int, option: dict[str, Any], letter_color: str, badges: list[tuple[str, str, str]]) -> None:
    """#41: one option as an aligned row: letter badge, text, then any badges on the right."""
    with st.container(border=True, horizontal=True, vertical_alignment="center"):
        st.badge(option_letter(index), color=letter_color)
        st.markdown(option.get("text", ""), width="stretch")
        for label, color, icon in badges:
            st.badge(label, color=color, icon=icon)


def _open_options(options: list[dict[str, Any]]) -> None:
    """#41: the options of the question being asked; no scores before the answer."""
    for i, option in enumerate(options):
        _option_row(i, option, "blue", [])


def _answered_options(options: list[dict[str, Any]], chosen: int | None) -> None:
    """#41: after the answer, every option with its score badge; the best one and the pick marked."""
    best = best_option(options)
    for i, option in enumerate(options):
        score = option.get("score")
        badges = [(f"{score}/10", score_color(score), ":material/grade:")]
        if i == chosen:
            badges.append((tr("choice.yours"), "primary", ":material/person:"))
        if i == best:
            badges.append((tr("choice.best"), "green", ":material/check_circle:"))
        letter_color = "green" if i == best else "red" if i == chosen else "gray"
        _option_row(i, option, letter_color, badges)


def question_block_card(
    block: dict[str, Any], total: int, extras: Callable[[dict | None], None], picker: Callable[[], None] | None = None,
) -> None:
    """One question in its own bordered box: the question, the messages about it, then its feedback.

    `block` comes from `interview.question_blocks()`. `extras(meta)` draws the
    cost caption (and, for developers, the retrieved passages) of a coach turn.
    `picker` (#41) draws the selectable options and their buttons in the open question's box.
    """
    with st.container(border=True):
        question = block.get("question")
        if question:
            qtype = _plain(tr(f"md.qtype.{question.get('type', '')}"))
            label = tr("md.question_n", n=block["number"], total=total) if block.get("number") else tr("md.next_question")
            st.markdown(f":blue[:material/help:] **{label}** :blue-badge[{qtype}]")
            st.markdown(question.get("text", ""))
            extras(block.get("meta"))

        options = (question or {}).get("options")
        for event in block["events"]:
            if options and event.get("choice") not in (None, SKIP_CHOICE):
                continue  # a pick is shown as "your choice" on its option row (#41)
            if event["kind"] == "answer":
                with st.chat_message("user", avatar=":material/person:"):
                    st.markdown(event["text"])
            else:
                with st.chat_message("assistant", avatar=":material/support_agent:"):
                    if event["kind"] == "note":
                        st.info(event["text"], icon=":material/info:")
                    else:
                        st.markdown(event["text"])
                    extras(event.get("meta"))

        feedback = block.get("feedback")
        if feedback and options:
            # Scores are shown only once the question is answered (#41).
            chosen = next((e["choice"] for e in reversed(block["events"]) if e.get("choice") is not None), None)
            _answered_options(options, chosen)
        if feedback:
            st.divider()
            _feedback(feedback)
            extras(feedback.get("meta"))
        elif picker:
            picker()  # the selectable options and their buttons
        elif options:
            _open_options(options)


def summary_card(summary: dict[str, Any], extras: Callable[[dict | None], None]) -> None:
    """The end-of-interview summary, after the last question's box."""
    with st.container(border=True):
        st.markdown(f":green[:material/flag:] **{tr('md.summary')}**")
        st.markdown(summary["text"])
        extras(summary.get("meta"))


def jd_analysis_card(data: dict[str, Any]) -> None:
    """The preparation plan: summary and seniority, skills as tags, question lists, gaps, numbered strategy."""
    with st.container(border=True):
        with st.container(horizontal=True, vertical_alignment="center"):
            st.markdown(f":blue[:material/badge:] **{tr('md.role_summary')}**")
            if data.get("seniority"):
                st.badge(_plain(data["seniority"]), color="blue", icon=":material/work:")
        st.markdown(data.get("role_summary", ""))

    skills = data.get("key_skills", [])
    if skills:
        with st.container(border=True):
            st.markdown(f":blue[:material/star:] **{tr('md.key_skills')}**")
            st.markdown(" ".join(f":blue-badge[{_plain(skill)}]" for skill in skills))

    _box(tr("md.focus_areas"), ":material/center_focus_strong:", data.get("focus_areas", []))
    left, right = st.columns(2)
    with left:
        _box(tr("md.technical_questions"), ":material/code:", data.get("likely_technical_questions", []))
    with right:
        _box(tr("md.behavioural_questions"), ":material/groups:", data.get("likely_behavioural_questions", []))
    _box(tr("md.skill_gaps"), ":material/trending_up:", data.get("skill_gaps_to_prepare", []), "orange")
    _box(tr("md.ask_interviewer"), ":material/forum:", data.get("questions_to_ask_interviewer", []), "violet")

    steps = data.get("prep_strategy", [])
    with st.container(border=True):
        st.markdown(f":green[:material/checklist:] **{tr('md.strategy')}**")
        st.markdown("\n".join(f"{i}. {clean_step(step)}" for i, step in enumerate(steps, 1)) if steps else "—")
