import pytest

from src import config, llm_client, pricing
from src.llm_client import LLMError
from src.pricing import ModelPricing

# Fixed test prices (USD per token), same order of magnitude as gpt-5-mini.
TEST_PRICES = {"openai/gpt-5-mini": ModelPricing(prompt=0.25e-6, completion=2e-6)}


@pytest.fixture(autouse=True)
def no_llm_network(monkeypatch):
    """Tests never reach OpenRouter: any call without an injected fake client fails.

    Tests pass a fake `client=` or patch `generate` / `embed`. Without this,
    a forgotten mock (e.g. the embedding call in the interview) would make a
    real, billed request whenever a key is present in .env.
    """

    def offline():
        raise LLMError("err.api")

    monkeypatch.setattr(llm_client, "get_client", offline)


@pytest.fixture(autouse=True)
def guard_off(monkeypatch):
    """The guard model (#36) is off by default, so fake clients in other tests
    don't have to start with a guard verdict. Guard tests use `guard_on`."""
    monkeypatch.setattr(config, "GUARD_ENABLED", False)


@pytest.fixture
def guard_on(monkeypatch):
    monkeypatch.setattr(config, "GUARD_ENABLED", True)


@pytest.fixture(autouse=True)
def no_pricing_network(monkeypatch):
    """Tests never call the models endpoint: by default prices are 'unavailable'."""

    def offline():
        raise OSError("network disabled in tests")

    monkeypatch.setattr(pricing, "fetch_pricing", offline)
    monkeypatch.setattr(pricing, "_cache", {"at": None, "prices": {}})


@pytest.fixture
def live_prices(monkeypatch):
    """Opt in to fixed prices, as if the models endpoint had answered."""
    monkeypatch.setattr(pricing, "fetch_pricing", lambda: dict(TEST_PRICES))
    return TEST_PRICES
