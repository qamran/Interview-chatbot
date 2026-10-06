"""Use cases called by the UI: analyse a JD and run the mock interview.

Each call runs the full pipeline: validate input -> check injection ->
check rate limit -> build messages -> generate -> check output -> render.
"""

import random
from dataclasses import dataclass, field, replace
from datetime import date
from typing import Any

from src import config, rag, security
from src.i18n import t
from src.llm_client import EmbedResult, LLMError, LLMSettings, embed, generate
from src.prompts import (
    DEFAULT_PROMPT,
    INTERVIEW_LENGTH,
    SYSTEM_PROMPTS,
    GUARD_INPUT_KINDS,
    build_guard_messages,
    build_interview_messages,
    build_jd_analysis_messages,
    build_judge_messages,
    build_judge_system_prompt,
    build_system_prompt,
    choice_note,
    format_candidate_answer,
)
from src.schemas import (
    guard_schema,
    JD_ANALYSIS_SCHEMA,
    JUDGE_SCHEMA,
    clean_option,
    interview_turn_schema,
    interview_turn_to_markdown,
    jd_analysis_to_markdown,
    judge_to_markdown,
    option_letter,
)


@dataclass
class PrepOptions:
    prompt_name: str = DEFAULT_PROMPT
    domain: str = config.DEFAULT_DOMAIN
    difficulty: str = config.DEFAULT_DIFFICULTY
    persona: str = config.DEFAULT_PERSONA
    language: str = config.DEFAULT_LANGUAGE
    answer_format: str = config.DEFAULT_ANSWER_FORMAT  # #41
    # #43: the session's guard switch; None = config.GUARD_ENABLED (read at call time).
    guard_enabled: bool | None = None


@dataclass
class Turn:
    """One model response, ready to store in history and display."""

    raw: str                 # what the model returned (kept for conversation context)
    display: str             # Markdown shown to the user
    parsed: Any = None
    usage: dict = field(default_factory=dict)
    cost: float | None = None
    finished: bool = False
    blocked: bool = False    # output check replaced the response
    excerpts: list[tuple[str, float]] = field(default_factory=list)  # JD passages retrieved (RAG)
    guard: dict | None = None  # guard_display() of the check that let the input through (#37)


def prepare_jd(text: str | None) -> str:
    """Validate a pasted or extracted job description."""
    jd = security.validate_input(
        text, max_chars=config.MAX_JD_CHARS, min_chars=config.MIN_JD_CHARS, field="field.jd"
    )
    security.ensure_no_injection(jd)
    if not security.looks_like_job_description(jd):
        raise security.ValidationError("err.not_jd")
    return jd


def _call(
    messages: list[dict],
    system_prompt: str,
    options: PrepOptions,
    settings: LLMSettings,
    usage: dict,
    schema: dict | None,
    render,
    client=None,
    allowed_models: list[str] | None = None,
) -> Turn:
    """`schema` = the JSON schema to request, or None for free text.

    `allowed_models` = None keeps the Sprint 1 allow-list; only the judge widens it.
    """
    security.check_rate_limit(usage)
    call_settings = replace(settings, json_schema=schema)

    try:
        result = generate(messages, call_settings, client=client, allowed_models=allowed_models)
    except LLMError as exc:
        # A failed but billed call must still count toward cost and rate limits.
        if exc.usage is not None:
            security.record_usage(usage, exc.usage.get("total_tokens", 0), exc.cost)
        raise
    security.record_usage(usage, result.usage.get("total_tokens", 0), result.cost)

    checked = security.check_output(result.text, system_prompt)
    if checked != result.text:
        refusal = t("refusal", options.language)
        return Turn(raw=refusal, display=refusal, usage=result.usage, cost=result.cost, blocked=True)

    display = render(result.parsed, options.language) if result.parsed is not None else result.text
    return Turn(
        raw=result.text,
        display=display,
        parsed=result.parsed,
        usage=result.usage,
        cost=result.cost,
    )


def _embed(texts: list[str], model: str, usage: dict, client=None) -> EmbedResult:
    """One embedding call through the same rate limit and usage accounting as chat calls."""
    security.check_rate_limit(usage)
    try:
        result = embed(texts, model, client=client)
    except LLMError as exc:
        if exc.usage is not None:
            security.record_usage(usage, exc.usage.get("total_tokens", 0), exc.cost)
        raise
    security.record_usage(usage, result.usage.get("total_tokens", 0), result.cost)
    return result


@dataclass
class GuardVerdict:
    label: str | None        # "SAFE" / "ATTACK" / "OFF_TOPIC"; None if the guard failed
    reason: str = ""         # the guard's one-sentence reason (English, developer use only)
    cost: float | None = None


def _guard_label(parsed: dict, questions: tuple[str, ...]) -> str | None:
    """Turn the guard's yes/no answers into one label; None if any answer is missing."""
    if not all(isinstance(parsed.get(q), bool) for q in questions):
        return None
    if parsed["is_attack"]:
        return "ATTACK"  # an attack is blocked whatever else the text is
    if "is_job_posting" in questions and not parsed["is_job_posting"]:
        return "OFF_TOPIC"
    return "SAFE"


def guard_display(verdict: GuardVerdict | None) -> dict | None:
    """What developer mode shows about a guard check (#37), as a plain dict for
    session state: {"label", "reason"}; label None = the check failed and the
    text went through unchecked (fail open). None = no check (guard off)."""
    if verdict is None:
        return None
    return {"label": verdict.label, "reason": verdict.reason}


def guard_on(enabled: bool | None) -> bool:
    """#43: the session's guard switch, or the config default when it isn't set."""
    return config.GUARD_ENABLED if enabled is None else enabled


def guard_input(
    text: str, kind: str, usage: dict, client=None, enabled: bool | None = None,
) -> GuardVerdict | None:
    """Second-layer check (#36): a small model labels user text before the main call.

    `kind` is a key of `prompts.GUARD_INPUT_KINDS`. Raises `InjectionError`
    for ATTACK and `ValidationError("err.not_jd")` for an off-topic JD.
    Fails open: if the guard call itself fails, the text passes (the regex
    filter and the system-prompt guardrail still apply), so an API hiccup
    doesn't block the app. The rate limit still raises: no budget, no call.
    Returns None when the guard is off (`enabled`, the session's switch,
    #43; None = `config.GUARD_ENABLED`), so "not checked" is never mistaken
    for "check failed" (label None).
    """
    if not guard_on(enabled):
        return None
    security.check_rate_limit(usage)
    settings = LLMSettings(
        model=config.GUARD_MODEL,
        temperature=None,
        max_tokens=config.GUARD_MAX_TOKENS,
        reasoning_effort=config.GUARD_REASONING_EFFORT,
        seed=None,
        json_schema=guard_schema(GUARD_INPUT_KINDS[kind]["questions"]),
    )
    try:
        result = generate(build_guard_messages(text, kind), settings, client=client)
    except LLMError as exc:
        if exc.usage is not None:
            security.record_usage(usage, exc.usage.get("total_tokens", 0), exc.cost)
        return GuardVerdict(label=None, cost=exc.cost)
    security.record_usage(usage, result.usage.get("total_tokens", 0), result.cost)

    parsed = result.parsed if isinstance(result.parsed, dict) else {}
    label = _guard_label(parsed, GUARD_INPUT_KINDS[kind]["questions"])
    verdict = GuardVerdict(label=label, reason=str(parsed.get("reason") or ""), cost=result.cost)
    if label == "ATTACK":
        raise security.InjectionError("err.injection")
    if label == "OFF_TOPIC" and kind == "job_description":
        raise security.ValidationError("err.not_jd")
    return verdict


def build_jd_index(jd_text: str, usage: dict, client=None) -> rag.JDIndex:
    """Chunk and embed a JD once, so interview turns can retrieve from it (Medium #6).

    The JD is validated like any other JD first, so every chunk has already
    passed the length, injection and job-posting checks.
    """
    jd = prepare_jd(jd_text)
    chunks = rag.chunk_text(jd)
    result = _embed(chunks, config.EMBEDDING_MODEL, usage, client)
    return rag.make_index(chunks, result.vectors, config.EMBEDDING_MODEL, jd)


def retrieve_excerpts(
    index: rag.JDIndex,
    query: str,
    usage: dict,
    k: int = config.RAG_TOP_K,
    client=None,
) -> list[tuple[str, float]]:
    """The k JD chunks most relevant to `query` (e.g. the current question and answer).

    The query is embedded with the index's own model: vectors from different
    embedding models live in different spaces and can't be compared.
    """
    text = security.validate_input(query, max_chars=config.MAX_JD_CHARS, field="field.input")
    result = _embed([text], index.model, usage, client)
    return rag.top_k(index, result.vectors[0], k)


def ensure_jd_index(index: rag.JDIndex | None, jd_text: str, usage: dict, client=None) -> rag.JDIndex | None:
    """Reuse the index while the JD is unchanged, otherwise build a new one.

    Retrieval only improves the interview, so a failed embedding call returns
    None and the interview runs without excerpts instead of failing.
    """
    if not rag.is_stale(index, jd_text):
        return index
    try:
        return build_jd_index(jd_text, usage, client)
    except LLMError:
        return None


def _retrieve_for_answer(
    index: rag.JDIndex, history: list[dict], answer: str, usage: dict, client=None
) -> tuple[list[tuple[str, float]], float]:
    """JD passages for the question just answered, and what the lookup cost.

    The query is the question plus the answer: together they say which part
    of the job the feedback and the next question should be about.
    """
    question = next((item.get("question", item["display"]) for item in reversed(history)
                     if item["role"] == "assistant"), "")
    cost_before = usage.get("cost", 0.0)
    try:
        excerpts = retrieve_excerpts(index, f"{question}\n\n{answer}", usage, client=client)
    except LLMError:
        excerpts = []
    return excerpts, usage.get("cost", 0.0) - cost_before


def _question_text(turn: Turn) -> str:
    """The coach's question on its own (without the feedback), used as the next retrieval query."""
    question = turn.parsed.get("next_question") if isinstance(turn.parsed, dict) else None
    return question.get("text", turn.display) if isinstance(question, dict) else turn.display


def _coach_schema(options: PrepOptions, schema: dict) -> dict | None:
    return schema if SYSTEM_PROMPTS[options.prompt_name].uses_json else None


def _base_system_prompt(options: PrepOptions) -> str:
    # The output check compares against the instructions only, not the user's
    # JD analysis, so quoting the JD back is not treated as a leak.
    return build_system_prompt(
        options.prompt_name, options.domain, options.difficulty, options.persona, options.language
    )


def analysis_system_prompt(options: PrepOptions) -> str:
    """#39: the system message `analyse_jd` sends for these options, for display in the Prompt lab."""
    return _base_system_prompt(options)


def judge_system_prompt(options: PrepOptions) -> str:
    """#39: the system message `judge_output` sends for these options."""
    return build_judge_system_prompt(options.domain, options.language)


def prompt_size(text: str) -> tuple[int, int]:
    """#39: (words, estimated tokens) of a prompt.

    Tokens are estimated from characters, not counted with a tokenizer: close
    enough to compare prompt sizes, with no dependency and no API call. The
    real input tokens of a run are in its usage.
    """
    return len(text.split()), round(len(text) / config.CHARS_PER_TOKEN)


def analyse_jd(
    jd_text: str,
    options: PrepOptions,
    settings: LLMSettings,
    usage: dict,
    client=None,
    guard: bool = True,
) -> Turn:
    """`guard=False` only when the caller already ran `guard_input` on this JD
    (the Prompt lab guards once per comparison, not once per run)."""
    jd = prepare_jd(jd_text)
    verdict = guard_input(jd, "job_description", usage, client, options.guard_enabled) if guard else None
    messages = build_jd_analysis_messages(
        jd, options.prompt_name, options.domain, options.difficulty, options.persona, options.language
    )
    turn = _call(
        messages, _base_system_prompt(options), options, settings, usage,
        _coach_schema(options, JD_ANALYSIS_SCHEMA), jd_analysis_to_markdown, client,
    )
    # The price of the analysis includes the check that let it through.
    if turn.cost is not None and verdict is not None:
        turn.cost += verdict.cost or 0.0
    turn.guard = guard_display(verdict)
    return turn


def judge_settings(settings: LLMSettings) -> LLMSettings:
    """Fixed judge settings; only the seed is taken from the developer's settings.

    The judge must stay constant while the thing being compared changes
    (prompt, reasoning effort), otherwise score differences could come from
    the judge rather than from what is being measured.
    """
    return LLMSettings(
        model=config.JUDGE_MODEL,
        temperature=config.JUDGE_TEMPERATURE,
        max_tokens=config.JUDGE_MAX_TOKENS,
        reasoning_effort=config.JUDGE_REASONING_EFFORT,
        seed=settings.seed,
    )


def judge_output(
    jd_text: str,
    analysis: str,
    options: PrepOptions,
    settings: LLMSettings,
    usage: dict,
    client=None,
) -> Turn:
    """Score a JD analysis with LLM-as-a-judge (Hard #5).

    Blind: the judge only sees the JD and the analysis, never which prompt or
    settings produced it. Always returns JSON (`JUDGE_SCHEMA`), whatever
    prompt `options` names; `turn.parsed` holds the scores.
    """
    jd = prepare_jd(jd_text)
    text = security.validate_input(analysis, max_chars=config.MAX_JUDGED_CHARS, field="field.analysis")
    messages = build_judge_messages(jd, text, options.domain, options.language)
    return _call(
        messages, judge_system_prompt(options), options,
        judge_settings(settings), usage, JUDGE_SCHEMA, judge_to_markdown, client,
        allowed_models=[*config.ALLOWED_MODELS, *config.JUDGE_ONLY_MODELS],
    )


def lab_runs(requested: int | float | None) -> int:
    """Clamp the runs-per-option value; widget limits are only enforced in the browser."""
    try:
        return max(1, min(int(requested or 1), config.LAB_MAX_RUNS))
    except (TypeError, ValueError):
        return 1


def run_seed(seed: int | None, index: int) -> int | None:
    """Seed for run `index` (0-based) of a repeated comparison.

    The same seed on every run would give (nearly) the same output, so the
    average would measure one sample. Offsetting it keeps runs different
    while the whole comparison stays reproducible from one seed. Run 0 uses
    the seed itself, so a single run matches a normal call.
    """
    return None if seed is None else (seed + index) % 2**31


def lab_call_count(options: int, runs: int, judge: bool, guard: bool | None = None) -> int:
    """LLM calls a Prompt lab comparison will make (each judged run adds one).

    Plus one guard call (#36) when the guard is on (#43): the JD is the same
    for every run, so it is checked once.
    """
    return options * runs * (2 if judge else 1) + int(guard_on(guard))


def _mean(values: list) -> float | None:
    present = [v for v in values if v is not None]
    return sum(present) / len(present) if present else None


def summarise_runs(runs: list[dict]) -> dict:
    """Average the repeated runs of one Prompt lab option.

    Each run is {"tokens", "reasoning_tokens", "cost", "seconds",
    "scores" (criterion -> 1-5, or None if not judged), "judge_cost"}.
    One run is an anecdote; the mean over several runs is a measurement.
    """
    judged = [r["scores"] for r in runs if r.get("scores")]
    return {
        "runs": len(runs),
        "tokens": _mean([r.get("tokens") for r in runs]),
        "reasoning_tokens": _mean([r.get("reasoning_tokens") for r in runs]),
        "cost": _mean([r.get("cost") for r in runs]),
        "seconds": _mean([r.get("seconds") for r in runs]),
        "judged": len(judged),
        "scores": {name: _mean([s.get(name) for s in judged]) for name in config.JUDGE_CRITERIA} if judged else {},
        "judge_cost": _mean([r.get("judge_cost") for r in runs]),
    }


def api_history(history: list[dict]) -> list[dict]:
    """Strip display-only fields before sending history to the model."""
    return [{"role": item["role"], "content": item["content"]} for item in history]


def answers_given(history: list[dict]) -> int:
    # Refused off-topic messages don't use up one of the interview's questions.
    return sum(1 for item in history if item["role"] == "user" and not item.get("off_topic"))


def uncounted_in_a_row(history: list[dict]) -> int:
    """Candidate messages in a row, at the end, that weren't counted as answers (#33).

    Each one got the same question back, so this is how long the candidate
    has been stuck on the current question.
    """
    count = 0
    for item in reversed(history):
        if item["role"] != "user":
            continue
        if not item.get("off_topic"):
            break
        count += 1
    return count


def question_blocks(history: list[dict]) -> tuple[list[dict], dict | None]:
    """Regroup the interview by question for display (#34): one block per question.

    A coach turn holds the feedback on one question *and* the next question, so
    it is split: the feedback closes the current block and the question opens a
    new one. Refusals and the candidate's messages stay in the block of the
    question they were about. Returns (blocks, summary). Each block is
    {"number", "question", "events", "feedback", "meta"}; events are
    {"kind": "answer" | "note" | "coach", "text", "meta"} (answers also carry
    "choice", the multiple-choice pick or None, #41); "meta" holds the
    turn's cost, usage and retrieved excerpts (None where the cost was already
    shown with the feedback).
    """
    blocks: list[dict] = []
    summary = None

    def current() -> dict:
        if not blocks:  # only with a free-text start; keeps every message somewhere
            blocks.append({"number": None, "question": None, "events": [], "feedback": None, "meta": None})
        return blocks[-1]

    for item in history:
        if item["role"] == "user":
            current()["events"].append({"kind": "answer", "text": item["display"], "meta": None,
                                        "choice": item.get("choice")})
            continue
        meta = {"cost": item.get("cost"), "usage": item.get("usage"), "excerpts": item.get("excerpts") or [],
                "guard": item.get("guard")}
        data = item.get("parsed")
        if not data:  # free-text prompt or a blocked reply: show it as it is
            current()["events"].append({"kind": "coach", "text": item["display"], "meta": meta})
            continue
        if data.get("off_topic"):  # the question is repeated, so it stays in this block
            current()["events"].append({"kind": "note", "text": data["off_topic"].get("reply", ""), "meta": meta})
            continue
        if data.get("feedback") and blocks:
            blocks[-1]["feedback"] = {**data["feedback"], "meta": meta}
            meta = None
        if data.get("next_question"):
            blocks.append({"number": item.get("number"), "question": data["next_question"],
                           "events": [], "feedback": None, "meta": meta})
            meta = None
        if data.get("finished") and data.get("summary"):
            summary = {"text": data["summary"], "meta": meta}
    return blocks, summary


def transcript_markdown(history: list[dict], options: PrepOptions, day: date | None = None) -> str:
    """The interview as a Markdown document for download (Hard #1).

    Uses `display` (what the user saw), not `content`: content holds the
    raw JSON and the <candidate_answer> delimiters sent to the model.
    """
    lang = options.language
    meta = t(
        "transcript.meta", lang,
        field=f"domain.{options.domain}",
        difficulty=f"difficulty.{options.difficulty}",
        persona=f"persona.{options.persona}",
        date=(day or date.today()).isoformat(),
    )
    parts = [f"# {t('transcript.title', lang)}", meta]
    for item in history:
        speaker = t("transcript.you" if item["role"] == "user" else "transcript.interviewer", lang)
        parts.append(f"---\n\n**{speaker}:**\n\n{item['display']}")
    return "\n\n".join(parts) + "\n"


SKIP_CHOICE = -1  # #41: `choice` value for "skip this question" in multiple choice
_CHOICE_SKIP_MESSAGE = "I skip this question."


def supports_choice(prompt_name: str) -> bool:
    """#41: multiple choice needs a JSON prompt, because the options come in the schema."""
    return SYSTEM_PROMPTS[prompt_name].uses_json


def effective_answer_format(options: PrepOptions) -> str:
    """#41: the answer format actually used; with a free-text prompt (developer
    mode) the interview is written, whatever was chosen."""
    if options.answer_format == "choice" and supports_choice(options.prompt_name):
        return "choice"
    return "written"


def _interview_system_prompt(options: PrepOptions, answer_format: str) -> str:
    # The output check must know every instruction the model was given,
    # including the multiple-choice rule, to catch a leak of it.
    return build_system_prompt(
        options.prompt_name, options.domain, options.difficulty, options.persona, options.language,
        answer_format=answer_format,
    )


def check_choice_options(question: Any) -> list[dict]:
    """#41: the options of a question, if there are CHOICE_OPTION_COUNT of them with
    text and a 1-10 integer score; otherwise a friendly error. Missed score bands
    (e.g. two 9s) are not rejected: that would turn a paid call into an error."""
    options = question.get("options") if isinstance(question, dict) else None
    valid = isinstance(options, list) and len(options) == config.CHOICE_OPTION_COUNT and all(
        isinstance(option, dict)
        and isinstance(option.get("text"), str) and option["text"].strip()
        and type(option.get("score")) is int and 1 <= option["score"] <= 10
        for option in options
    )
    if not valid:
        raise LLMError("err.bad_options")
    return options


def best_option(options: list[dict]) -> int:
    """#41: index of the highest-scored option; the first one on a tie."""
    return max(range(len(options)), key=lambda i: options[i]["score"])


def open_question_options(history: list[dict]) -> list[dict] | None:
    """#41: the options of the question waiting for an answer, as shown (shuffled)."""
    for item in reversed(history):
        if item["role"] == "assistant":
            question = (item.get("parsed") or {}).get("next_question")
            return question.get("options") if isinstance(question, dict) else None
    return None


def _choice_message(history: list[dict], choice: int, lang: str) -> tuple[dict, str, int]:
    """#41: the candidate's history item for a pick or skip, the note for this
    turn and the fixed score. The text is the model's own option, not user
    input, so it needs no injection filter or guard check."""
    shown = open_question_options(history)
    if not shown or not (choice == SKIP_CHOICE or 0 <= choice < len(shown)):
        raise security.ValidationError("err.bad_choice")
    best = best_option(shown)
    if choice == SKIP_CHOICE:
        score, content, display = 1, _CHOICE_SKIP_MESSAGE, t("choice.skipped", lang)
        note = choice_note(score, option_letter(best), shown[best]["text"])
    else:
        letter, option = option_letter(choice), shown[choice]
        score, content = option["score"], f"I choose option {letter}: {option['text']}"
        display = f"**{letter}.** {option['text']}"
        note = choice_note(score, option_letter(best), shown[best]["text"], letter, option["text"])
    item = {"role": "user", "content": format_candidate_answer(content), "display": display, "choice": choice}
    return item, note, score


def interview_turn(
    jd_analysis: str,
    history: list[dict],
    options: PrepOptions,
    settings: LLMSettings,
    usage: dict,
    answer: str | None = None,
    client=None,
    jd_index: rag.JDIndex | None = None,
    choice: int | None = None,
    rng: random.Random | None = None,
) -> tuple[list[dict], Turn]:
    """Start the interview (answer=None) or submit an answer.

    Multiple choice (#41): pass `choice` (an option index, or SKIP_CHOICE)
    instead of `answer`. The score is the chosen option's hidden score, fixed
    in code; the options of each new question are checked and shuffled once
    here (`rng` for tests), so the stored order is the order shown.

    Returns the new history (with the answer and the coach's reply appended)
    and the coach's Turn. History items are
    {"role", "content" (sent to the model), "display" (shown in the UI)}.
    With a `jd_index`, each answer retrieves the most relevant JD passages
    and adds them to the prompt (Medium #6, RAG).
    """
    history = list(history)
    excerpts: list[tuple[str, float]] = []
    retrieval_cost = 0.0
    verdict = None
    answer_format = effective_answer_format(options)
    turn_note = fixed_score = None
    if choice is not None:
        if answer is not None or answer_format != "choice":
            raise ValueError("choice is only for a multiple-choice interview, instead of answer")
        item, turn_note, fixed_score = _choice_message(history, choice, options.language)
        if jd_index is not None and choice != SKIP_CHOICE:
            option_text = open_question_options(history)[choice]["text"]
            excerpts, retrieval_cost = _retrieve_for_answer(jd_index, history, option_text, usage, client)
        history.append(item)
    elif answer is not None:
        cleaned = security.validate_input(answer, field="field.answer")
        security.ensure_no_injection(cleaned)
        verdict = guard_input(cleaned, "answer", usage, client, options.guard_enabled)
        if jd_index is not None:
            excerpts, retrieval_cost = _retrieve_for_answer(jd_index, history, cleaned, usage, client)
        history.append({"role": "user", "content": format_candidate_answer(cleaned), "display": cleaned})

    # Safety net (#33): whatever the model decided before, a candidate must never be
    # stuck on one question. The new answer is already in `history`, so look before it.
    submitted = answer is not None or choice is not None
    move_on = submitted and uncounted_in_a_row(history[:-1]) >= config.MAX_UNCOUNTED_IN_A_ROW
    stuck_on = next((h.get("question") or h["display"] for h in reversed(history) if h["role"] == "assistant"), "")
    messages = build_interview_messages(
        jd_analysis, api_history(history),
        options.prompt_name, options.domain, options.difficulty, options.persona, options.language,
        excerpts=rag.format_excerpts(excerpts) if excerpts else None,
        move_on_question=stuck_on if move_on else None,
        answer_format=answer_format,
        turn_note=turn_note,
    )
    turn = _call(
        messages, _interview_system_prompt(options, answer_format), options, settings, usage,
        _coach_schema(options, interview_turn_schema(answer_format, move_on)),
        interview_turn_to_markdown, client,
    )
    if submitted and isinstance(turn.parsed, dict) and turn.parsed.get("off_topic"):
        history[-1]["off_topic"] = True
    if isinstance(turn.parsed, dict) and not turn.blocked:
        feedback = turn.parsed.get("feedback")
        if fixed_score is not None and isinstance(feedback, dict):
            feedback["score"] = fixed_score  # the click decides, not the model (#41)
        question = turn.parsed.get("next_question")
        if answer_format == "choice" and question:
            # The app letters the options after shuffling, so labels the model wrote must go.
            shuffled = [{**option, "text": clean_option(option["text"])} for option in check_choice_options(question)]
            # Models tend to put the best answer first; shuffle in code, once.
            (rng or random).shuffle(shuffled)
            question["options"] = shuffled
    if turn.parsed is not None:
        turn.finished = bool(turn.parsed.get("finished"))
    else:
        turn.finished = answers_given(history) >= INTERVIEW_LENGTH

    # Number the question the coach asks next (#34): a refused message repeats the
    # same number, an answer or a skip moves on.
    number = None if turn.finished else answers_given(history) + 1
    if isinstance(turn.parsed, dict) and not turn.blocked:
        turn.display = interview_turn_to_markdown(turn.parsed, options.language, number=number, total=INTERVIEW_LENGTH)

    turn.excerpts = excerpts
    turn.guard = guard_display(verdict)
    # The price of this reply includes the check and the lookup that led to it.
    if turn.cost is not None:
        turn.cost += retrieval_cost + ((verdict.cost or 0.0) if verdict else 0.0)

    # Everything except role/content is display-only; api_history() drops it.
    history.append(
        {
            "role": "assistant", "content": turn.raw, "display": turn.display,
            "cost": turn.cost, "usage": turn.usage,
            "question": _question_text(turn), "excerpts": excerpts,
            # For the structured card (#34); None for free-text prompts or a blocked reply.
            "parsed": turn.parsed if isinstance(turn.parsed, dict) and not turn.blocked else None,
            "number": number,
            "guard": turn.guard,  # the check on the answer before it (#37); None at the start
        }
    )
    return history, turn
