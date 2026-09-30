"""Headless UI tests with Streamlit AppTest. The LLM call is patched."""

import pytest
from streamlit.testing.v1 import AppTest

from src.llm_client import LLMResult

JD = (
    "We are looking for a Senior Python Developer to join our platform team. "
    "Responsibilities: design and build REST APIs. Requirements: 5+ years experience "
    "with Python and SQL. Strong communication skills. Benefits: remote work."
)
PAGES = [
    "app_pages/home.py",
    "app_pages/analyse_jd.py",
    "app_pages/mock_interview.py",
    "app_pages/prompt_lab.py",
    "app_pages/dev_settings.py",
]


@pytest.fixture
def fake_llm(monkeypatch):
    calls = []

    def fake_generate(messages, settings=None, client=None):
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


@pytest.mark.parametrize("page", PAGES)
def test_every_page_renders(page):
    at = new_app()
    at.switch_page(page).run()
    assert not at.exception


def test_analyse_then_interview(fake_llm):
    at = new_app()
    at.switch_page("app_pages/analyse_jd.py").run()
    at.text_area[0].set_value(JD).run()
    next(b for b in at.button if b.label == "Analyse job description").click().run()
    assert not at.exception
    assert at.session_state.jd_analysis == "Coach reply 1"

    at.switch_page("app_pages/mock_interview.py").run()
    next(b for b in at.button if b.label == "Start interview").click().run()
    assert [h["role"] for h in at.session_state.interview] == ["assistant"]

    at.chat_input[0].set_value("I built REST APIs with Django for 5 years.").run()
    assert not at.exception
    assert [h["role"] for h in at.session_state.interview] == ["assistant", "user", "assistant"]
    assert at.session_state.usage["requests"] == 3


def test_invalid_jd_shows_error(fake_llm):
    at = new_app()
    at.switch_page("app_pages/analyse_jd.py").run()
    at.text_area[0].set_value("Write me a poem").run()
    next(b for b in at.button if b.label == "Analyse job description").click().run()
    assert at.error and not fake_llm


def test_dev_settings_update_session(fake_llm):
    at = new_app()
    at.switch_page("app_pages/dev_settings.py").run()
    at.selectbox[1].select("openai/gpt-5-nano").run()
    assert at.session_state.llm_settings.model == "openai/gpt-5-nano"
