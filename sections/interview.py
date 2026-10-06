import streamlit as st

from src import config
from src.cards import question_block_card, summary_card
from src.interview import (
    SKIP_CHOICE, answers_given, effective_answer_format, ensure_jd_index, interview_turn, open_question_options,
    question_blocks, supports_choice, transcript_markdown,
)
from src.prompts import INTERVIEW_LENGTH
from src.schemas import option_letter
from src.ui import (
    cost_caption, current_options, domain_label, label_func, locked_section, reset_interview, run_blocking, section, tr,
)


def _options() -> None:
    """Difficulty and interviewer persona, chosen before the interview starts.

    Only shown before the first question: the system prompt is rebuilt every
    turn, so changing them mid-interview would switch style halfway through.
    """
    with st.container(horizontal=True):
        st.session_state.difficulty = st.segmented_control(
            tr("interview.difficulty"),
            config.DIFFICULTIES,
            default=st.session_state.difficulty,
            required=True,
            format_func=label_func("difficulty."),
            help=tr("interview.difficulty_help"),
            key="difficulty_select",
        )
        st.session_state.persona = st.segmented_control(
            tr("interview.persona"),
            config.PERSONAS,
            default=st.session_state.persona,
            required=True,
            format_func=label_func("persona."),
            help=tr("interview.persona_help"),
            key="persona_select",
        )
    # Multiple choice needs a JSON prompt; only a developer can pick a free-text one (#41).
    available = supports_choice(st.session_state.prompt_name)
    st.session_state.answer_format = st.segmented_control(
        tr("interview.answer_format"),
        config.ANSWER_FORMATS,
        default=st.session_state.answer_format,
        required=True,
        format_func=label_func("answer_format."),
        help=tr("interview.answer_format_help"),
        disabled=not available,
        key="answer_format_select",
    )
    if not available:
        st.caption(tr("interview.choice_needs_json"))


def _excerpts(excerpts: list[tuple[str, float]]) -> None:
    """Developer mode: the JD passages retrieved for this reply (Medium #6)."""
    with st.expander(tr("interview.excerpts", n=len(excerpts)), icon=":material/manage_search:"):
        for chunk, score in excerpts:
            st.caption(tr("interview.similarity", score=f"{score:.2f}"))
            st.text(chunk)


def _extras(meta: dict | None) -> None:
    """Under a coach turn: what it cost, and for developers the retrieved JD passages."""
    if not meta:
        return
    cost_caption(meta.get("cost"), meta.get("usage"), meta.get("guard"))
    if st.session_state.get("dev_mode") and meta.get("excerpts"):
        _excerpts(meta["excerpts"])


def _select_option(key: str, index: int) -> None:
    st.session_state[key] = index


def _choice_picker(options: list[dict], turn: int) -> None:
    """#41: each option is a full-width button; clicking one selects it (and
    unselects any other), so at most one is selected. The selected one is drawn
    as primary with a check. The state key changes every turn, so a new question
    starts with nothing selected."""
    key = f"choice_pick_{turn}"
    picked = st.session_state.get(key)
    st.caption(tr("choice.label"))
    for i, option in enumerate(options):
        selected = picked == i
        st.button(
            f"**{option_letter(i)}.** {option['text']}",
            type="primary" if selected else "secondary",
            icon=":material/check_circle:" if selected else ":material/radio_button_unchecked:",
            width="stretch",
            wrap=True,
            on_click=_select_option,
            args=(key, i),
            key=f"choice_option_{turn}_{i}",
        )
    with st.container(horizontal=True):
        if st.button(tr("choice.submit"), type="primary", icon=":material/send:",
                     disabled=picked is None, key="choice_submit"):
            _run_turn(choice=picked)
        if st.button(tr("choice.skip"), type="tertiary", icon=":material/skip_next:", key="choice_skip"):
            _run_turn(choice=SKIP_CHOICE)


def _run_turn(answer: str | None = None, choice: int | None = None) -> None:
    def work() -> None:
        # No API call while the JD is unchanged; one embedding call otherwise.
        st.session_state.jd_index = ensure_jd_index(
            st.session_state.jd_index, st.session_state.jd_text, st.session_state.usage
        )
        history, turn = interview_turn(
            st.session_state.jd_analysis,
            st.session_state.interview,
            current_options(),
            st.session_state.llm_settings,
            st.session_state.usage,
            answer=answer,
            jd_index=st.session_state.jd_index,
            choice=choice,
        )
        st.session_state.interview = history
        st.session_state.interview_finished = turn.finished

    # The page is blocked until the reply arrives, so a click can't cancel it (#24).
    run_blocking(tr("interview.thinking"), work)


def render() -> None:
    if not st.session_state.jd_analysis:
        locked_section(tr("section.interview"), tr("interview.need_jd"))
        return

    with section(tr("section.interview"), "section_interview"):

        history = st.session_state.interview
        answered = answers_given(history)

        with st.container(horizontal=True, vertical_alignment="center"):
            st.caption(
                tr(
                    "interview.progress",
                    field=domain_label(st.session_state.domain),
                    n=min(answered + 1, INTERVIEW_LENGTH),
                    total=INTERVIEW_LENGTH,
                )
            )
            if history:
                # on_click="ignore": downloading must not rerun the page.
                st.download_button(
                    tr("interview.download"),
                    data=transcript_markdown(history, current_options()),
                    file_name="interview-transcript.md",
                    mime="text/markdown",
                    icon=":material/download:",
                    type="tertiary",
                    on_click="ignore",
                    key="transcript_download",
                )
            if history and st.button(
                tr("interview.restart"), icon=":material/restart_alt:", type="tertiary", key="restart_button"
            ):
                reset_interview()
                st.rerun()

        if not history:
            st.markdown(tr("interview.intro", total=INTERVIEW_LENGTH))
            _options()
            if st.button(tr("interview.start"), type="primary", icon=":material/play_arrow:", key="start_button"):
                _run_turn()
            return

        # Multiple choice (#41): the open question's options replace the chat input.
        choice_mode = effective_answer_format(current_options()) == "choice"
        open_options = None
        if choice_mode and not st.session_state.interview_finished:
            open_options = open_question_options(history)

        if any(item.get("parsed") for item in history):
            # JSON prompts: one bordered box per question (#34).
            blocks, summary = question_blocks(history)
            for i, block in enumerate(blocks):
                is_open = open_options and i == len(blocks) - 1 and not block.get("feedback")
                picker = (lambda: _choice_picker(open_options, len(history))) if is_open else None
                question_block_card(block, INTERVIEW_LENGTH, _extras, picker)
            if summary:
                summary_card(summary, _extras)
        else:
            # Free-text prompts (developer mode) have no structure to regroup.
            for item in history:
                avatar = ":material/person:" if item["role"] == "user" else ":material/support_agent:"
                with st.chat_message(item["role"], avatar=avatar):
                    st.markdown(item["display"])
                    if item["role"] == "assistant":
                        _extras(item)

        if st.session_state.interview_finished:
            st.success(tr("interview.done"), icon=":material/check_circle:")
            return
        if open_options:
            return

        # Inside the container, so the chat input sits inline instead of
        # pinned to the bottom of the whole page.
        answer = st.chat_input(
            tr("interview.placeholder"),
            max_chars=config.MAX_INPUT_CHARS,
            submit_mode="disable",
            key="answer_input",
        )
        if answer:
            with st.chat_message("user", avatar=":material/person:"):
                st.markdown(answer)
            _run_turn(answer)
