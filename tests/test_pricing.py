import io
import json

import pytest

from src import config, pricing
from src.llm_client import generate
from src.pricing import ModelPricing, calculate_cost, fetch_pricing, get_model_pricing, per_million
from tests.test_llm_client import MESSAGES, fake_client


def test_calculate_cost_input_and_output_priced_separately():
    usage = {"prompt_tokens": 1000, "completion_tokens": 500, "total_tokens": 1500}
    cost = calculate_cost(usage, ModelPricing(prompt=0.25e-6, completion=2e-6))
    assert cost == pytest.approx(1000 * 0.25e-6 + 500 * 2e-6)  # 0.00025 + 0.001


def test_per_million():
    assert per_million(0.25e-6) == pytest.approx(0.25)


def test_fetch_pricing_parses_both_endpoints_and_keeps_allowed_models(monkeypatch):
    bodies = {
        config.OPENROUTER_MODELS_URL: {"data": [
            {"id": "openai/gpt-5-mini", "pricing": {"prompt": "0.00000025", "completion": "0.000002"}},
            {"id": "some/other-model", "pricing": {"prompt": "1", "completion": "1"}},
        ]},
        # Embedding models are listed separately and have no output price.
        config.OPENROUTER_EMBEDDING_MODELS_URL: {"data": [
            {"id": "qwen/qwen3-embedding-8b", "pricing": {"prompt": "0.00000001"}},
            {"id": "some/other-embedding", "pricing": {"prompt": "1"}},
        ]},
    }

    def fake_urlopen(url, timeout):
        return io.BytesIO(json.dumps(bodies[url]).encode())

    monkeypatch.setattr(pricing.urllib.request, "urlopen", fake_urlopen)
    monkeypatch.setattr(pricing, "fetch_pricing", fetch_pricing)  # undo the conftest block
    prices = pricing.fetch_pricing()
    assert prices == {
        "openai/gpt-5-mini": ModelPricing(prompt=0.25e-6, completion=2e-6),
        "qwen/qwen3-embedding-8b": ModelPricing(prompt=0.01e-6, completion=0.0),
    }


def test_prices_are_cached(monkeypatch):
    calls = []

    def counting():
        calls.append(1)
        return {"openai/gpt-5-mini": ModelPricing(1e-6, 2e-6)}

    monkeypatch.setattr(pricing, "fetch_pricing", counting)
    get_model_pricing("openai/gpt-5-mini")
    get_model_pricing("openai/gpt-5-mini")
    assert len(calls) == 1


def test_unavailable_prices_return_none():
    assert get_model_pricing("openai/gpt-5-mini") is None


def test_generate_uses_calculated_cost_and_keeps_reported(live_prices):
    # fake_client usage: 10 input + 5 output tokens; OpenRouter reports 0.0001.
    result = generate(MESSAGES, client=fake_client("Hi"))
    assert result.cost == pytest.approx(10 * 0.25e-6 + 5 * 2e-6)
    assert result.reported_cost == 0.0001


def test_generate_falls_back_to_reported_cost_without_prices():
    result = generate(MESSAGES, client=fake_client("Hi"))
    assert result.cost == result.reported_cost == 0.0001


def test_format_usd():
    from src.ui import format_usd

    assert format_usd(0.0038) == "$0.0038"
    assert format_usd(0.00004) == "< $0.0001"
