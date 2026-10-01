"""Headless UI tests of the single-page app with Streamlit AppTest. The LLM call is patched."""

import json

import pytest
from streamlit.testing.v1 import AppTest

from src import config
from src.llm_client import EmbedResult, LLMResult
from src.prompts import DIFFICULTY_GUIDES, PERSONA_GUIDES

JD = (
    "We are looking for a Senior Python Developer to join our platform team. "
    "Responsibilities: design and build REST APIs. Requirements: 5+ years experience "
    "with Python and SQL. Strong communication skills. Benefits: remote work."
)


@pytest.fixture
def fake_llm(monkeypatch):
    calls = []

    def fake_generate(messages, settings=None, client=None, allowed_models=None):
        calls.append(messages)
        return LLMResult(
            text=f"Coach reply {len(calls)}",
            model="openai/gpt-5-mini",
            usage={"total_tokens": 100},
            cost=0.001,
        )

    monkeypatch.setattr("src.interview.generate", fake_generate)
    return calls


def new_app() -> AppTest:
    return AppTest.from_file("../app.py", default_timeout=30).run()


def set_language(at: AppTest, code: str) -> None:
    at.selectbox(key="language_select").select(code).run()


def analyse(at: AppTest, text: str = JD) -> None:
    at.text_area(key="jd_draft").set_value(text).run()
    at.button(key="analyse_button").click().run()


def test_single_page_renders_all_user_sections():
    at = new_app()
    assert not at.exception
    assert at.title[0].value == "Interview Prep Coach"
    subheaders = [s.value for s in at.subheader]
    assert {"1. Choose your field", "2. Analyse the job", "3. Mock interview"} <= set(subheaders)
    assert "Prompt lab" not in subheaders  # developer only


def test_developer_mode_shows_settings_and_prompt_lab_below_unstarted_interview():
    at = new_app()
    at.toggle(key="dev_mode").set_value(True).run()
    assert not at.exception
    assert "Prompt lab" in [s.value for s in at.subheader]
    assert at.selectbox(key="dev_model").value == "openai/gpt-5-mini"


def test_analyse_then_interview(fake_llm):
    at = new_app()
    analyse(at)
    assert not at.exception
    assert at.session_state.jd_analysis == "Coach reply 1"

    at.button(key="start_button").click().run()
    assert [h["role"] for h in at.session_state.interview] == ["assistant"]

    at.chat_input(key="answer_input").set_value("I built REST APIs with Django for 5 years.").run()
    assert not at.exception
    assert [h["role"] for h in at.session_state.interview] == ["assistant", "user", "assistant"]
    assert at.session_state.usage["requests"] == 3


@pytest.fixture
def fake_embed(monkeypatch):
    """Keyword 'embeddings' so retrieval runs in the app without the network."""
    calls = []

    def embed(texts, model=config.EMBEDDING_MODEL, client=None):
        calls.append(texts)
        vectors = [[float("django" in t.lower()), float("remote" in t.lower()), 0.01] for t in texts]
        return EmbedResult(vectors=vectors, model=model, usage={"total_tokens": 5 * len(texts)}, cost=1e-7)

    monkeypatch.setattr("src.interview.embed", embed)
    return calls


def test_interview_retrieves_jd_passages_shown_only_in_developer_mode(fake_llm, fake_embed):
    at = new_app()
    analyse(at)
    at.button(key="start_button").click().run()
    assert len(fake_embed) == 1  # the JD is indexed once, when the interview starts
    at.chat_input(key="answer_input").set_value("I built REST APIs with Django for 5 years.").run()

    assert not at.exception
    assert len(fake_embed) == 2  # one query for the answer; the index is reused
    assert at.session_state.interview[-1]["excerpts"]
    assert "<job_excerpts>\n" in fake_llm[-1][0]["content"]
    # Candidates don't see the retrieval details; developers see passage and score.
    assert not [c for c in captions(at) if c.startswith("Similarity")]
    at.toggle(key="dev_mode").set_value(True).run()
    assert [c for c in captions(at) if c.startswith("Similarity")]
    assert any("Senior Python Developer" in t.value for t in at.text)


def test_difficulty_and_persona_shape_interview_prompt(fake_llm):
    at = new_app()
    analyse(at)
    assert at.segmented_control(key="difficulty_select").value == "medium"
    assert at.segmented_control(key="persona_select").value == "neutral"

    at.segmented_control(key="difficulty_select").set_value("hard").run()
    at.segmented_control(key="persona_select").set_value("strict").run()
    at.button(key="start_button").click().run()
    assert not at.exception
    system = fake_llm[-1][0]["content"]
    assert DIFFICULTY_GUIDES["hard"] in system
    assert PERSONA_GUIDES["strict"] in system
    # Locked once the interview has started.
    assert not [w for w in at.segmented_control if w.key == "difficulty_select"]


def test_difficulty_and_persona_survive_language_switch(fake_llm):
    at = new_app()
    analyse(at)
    at.segmented_control(key="difficulty_select").set_value("easy").run()
    at.segmented_control(key="persona_select").set_value("friendly").run()
    set_language(at, "ur")
    assert not at.exception
    assert at.session_state.difficulty == "easy"
    assert at.segmented_control(key="persona_select").value == "friendly"


def test_prompt_lab_compares_reasoning_efforts(monkeypatch):
    efforts = []

    def fake_generate(messages, settings=None, client=None, allowed_models=None):
        efforts.append(settings.reasoning_effort)
        return LLMResult(
            text=f"Analysis at {settings.reasoning_effort}",
            model="openai/gpt-5-mini",
            usage={"total_tokens": 100, "reasoning_tokens": 40},
            cost=0.001,
        )

    monkeypatch.setattr("src.interview.generate", fake_generate)
    at = new_app()
    at.toggle(key="dev_mode").set_value(True).run()
    at.segmented_control(key="lab_mode").set_value("settings").run()
    at.selectbox(key="lab_prompt").select("few_shot").run()
    at.pills(key="lab_efforts").set_value(["high", "minimal"]).run()
    at.text_area(key="lab_jd").set_value(JD).run()
    at.button(key="lab_run").click().run()

    assert not at.exception
    assert efforts == ["minimal", "high"]  # natural order, not click order
    results = at.session_state.lab_results
    assert [(r["kind"], r["value"]) for r in results] == [("effort", "minimal"), ("effort", "high")]
    assert results[0]["runs"][0]["reasoning_tokens"] == 40
    # The sidebar settings are not changed by the experiment.
    assert at.session_state.llm_settings.reasoning_effort == "low"


def test_prompt_lab_judge_scores_repeated_runs(monkeypatch):
    calls, seeds = [], []
    verdict = {
        "relevance": {"reason": "Tailored.", "score": 5},
        "depth": {"reason": "Thin.", "score": 3},
        "structure": {"reason": "Clear.", "score": 4},
        "overall_comment": "Good.",
    }

    def fake_generate(messages, settings=None, client=None, allowed_models=None):
        # Tell judge calls apart by the schema they request: the judge may use
        # the same model as the analysis.
        is_judge = (settings.json_schema or {}).get("name") == "judge_scores"
        calls.append(("judge" if is_judge else "analysis", settings.model, settings.reasoning_effort))
        seeds.append(settings.seed)
        if is_judge:
            return LLMResult(text=json.dumps(verdict), model=settings.model, parsed=verdict,
                             usage={"total_tokens": 50}, cost=0.002)
        return LLMResult(text="Analysis", model=settings.model, usage={"total_tokens": 100}, cost=0.001)

    monkeypatch.setattr("src.interview.generate", fake_generate)
    at = new_app()
    at.toggle(key="dev_mode").set_value(True).run()
    at.toggle(key="dev_set_seed").set_value(True).run()
    at.number_input(key="dev_seed").set_value(42).run()
    at.pills(key="lab_prompts").set_value(["zero_shot", "few_shot"]).run()
    at.text_area(key="lab_jd").set_value(JD).run()
    at.toggle(key="lab_judge").set_value(True).run()
    at.number_input(key="lab_runs").set_value(2).run()
    assert any("8 LLM calls" in c for c in captions(at))
    at.button(key="lab_run").click().run()

    assert not at.exception
    # Each run: one analysis with the developer's settings, then one judge call with the judge's.
    assert calls == [
        ("analysis", config.DEFAULT_MODEL, config.DEFAULT_REASONING_EFFORT),
        ("judge", config.JUDGE_MODEL, config.JUDGE_REASONING_EFFORT),
    ] * 4
    # Run i uses seed + i for its analysis and its judge call; each option restarts at the seed.
    assert seeds == [42, 42, 43, 43] * 2
    assert at.session_state.llm_settings.seed == 42  # the sidebar setting is unchanged
    results = at.session_state.lab_results
    assert [len(r["runs"]) for r in results] == [2, 2]
    assert results[0]["runs"][0]["scores"] == {"relevance": 5, "depth": 3, "structure": 4}
    assert "Relevance" in at.dataframe[0].value.columns
    assert at.session_state.usage["requests"] == 8


def test_prompt_lab_blocks_comparison_over_session_limit(fake_llm):
    at = new_app()
    at.toggle(key="dev_mode").set_value(True).run()
    at.text_area(key="lab_jd").set_value(JD).run()
    at.session_state.usage["requests"] = config.MAX_REQUESTS_PER_SESSION - 3
    at.run()  # 5 prompts x 1 run = 5 calls > 3 left
    assert at.warning and "only 3 are left" in at.warning[0].value
    assert at.button(key="lab_run").disabled


def test_transcript_download_appears_once_interview_started(fake_llm):
    at = new_app()
    analyse(at)
    assert not [b for b in at.get("download_button") if b.proto.id.endswith("transcript_download")]
    at.button(key="start_button").click().run()
    assert not at.exception
    assert len(at.get("download_button")) == 1


def captions(at: AppTest) -> list[str]:
    return [c.value for c in at.caption]


def test_response_cost_shown_to_users_and_tokens_only_to_developers(fake_llm):
    at = new_app()
    analyse(at)
    at.button(key="start_button").click().run()
    assert not at.exception
    cost_lines = [c for c in captions(at) if c.startswith("This response cost")]
    assert cost_lines == ["This response cost $0.0010", "This response cost $0.0010"]  # plan + first question
    assert not any("input +" in c for c in captions(at))

    at.toggle(key="dev_mode").set_value(True).run()
    assert any("$0.0010 · 0 input + 0 output tokens" in c for c in captions(at))
    assert any("prices" in c.lower() for c in captions(at))  # sidebar price line (unavailable in tests)


def test_invalid_jd_shows_error(fake_llm):
    at = new_app()
    analyse(at, "Write me a poem")
    assert at.error and not fake_llm


def test_dev_settings_update_session(fake_llm):
    at = new_app()
    at.toggle(key="dev_mode").set_value(True).run()
    at.selectbox(key="dev_model").select("openai/gpt-5-nano").run()
    assert at.session_state.llm_settings.model == "openai/gpt-5-nano"


def test_dev_seed_toggle_sets_and_clears_seed(fake_llm):
    at = new_app()
    at.toggle(key="dev_mode").set_value(True).run()
    assert at.session_state.llm_settings.seed is None
    at.toggle(key="dev_set_seed").set_value(True).run()
    at.number_input(key="dev_seed").set_value(123).run()
    assert at.session_state.llm_settings.seed == 123
    at.toggle(key="dev_set_seed").set_value(False).run()
    assert at.session_state.llm_settings.seed is None


def test_language_switch_translates_ui_and_prompt(fake_llm):
    at = new_app()
    set_language(at, "de")
    assert at.session_state.language == "de"
    assert "2. Stelle analysieren" in [s.value for s in at.subheader]

    analyse(at)
    assert not at.exception
    assert "Write every response in German" in fake_llm[-1][0]["content"]


def test_language_switch_resets_interview(fake_llm):
    at = new_app()
    at.session_state.interview = [{"role": "assistant", "content": "Q1", "display": "Q1"}]
    at.run()
    set_language(at, "fr")
    assert at.session_state.interview == []


def test_unsubmitted_inputs_survive_language_switch(fake_llm):
    at = new_app()
    at.text_area(key="jd_draft").set_value("draft JD text").run()
    set_language(at, "de")
    assert at.text_area(key="jd_draft").value == "draft JD text"

    at.toggle(key="dev_mode").set_value(True).run()
    at.text_area(key="lab_jd").set_value("lab JD").run()
    at.pills(key="lab_prompts").set_value(["few_shot"]).run()
    set_language(at, "fr")
    assert at.text_area(key="lab_jd").value == "lab JD"
    assert at.pills(key="lab_prompts").value == ["few_shot"]


def test_stale_analysis_notice_and_reanalyse(fake_llm):
    at = new_app()
    analyse(at)
    assert not at.warning

    set_language(at, "ar")
    assert at.warning  # plan is in English, UI is Arabic
    at.button(key="reanalyse_button").click().run()
    assert not at.exception
    assert at.session_state.jd_analysis_language == "ar"
    assert "Write every response in Arabic" in fake_llm[-1][0]["content"]
    assert not at.warning


def test_errors_are_translated(fake_llm):
    at = new_app()
    set_language(at, "es")
    analyse(at, "Escríbeme un poema")
    assert "demasiado corta" in at.error[0].value
