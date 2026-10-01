import pytest

from src import pricing
from src.pricing import ModelPricing

# Fixed test prices (USD per token), same order of magnitude as gpt-5-mini.
TEST_PRICES = {"openai/gpt-5-mini": ModelPricing(prompt=0.25e-6, completion=2e-6)}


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
