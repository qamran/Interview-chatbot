"""Model prices from the OpenRouter models endpoint and per-call cost (Medium #3).

Prices are public and the same for every user, so one module-level cache is
shared by all sessions and refreshed hourly. This is not an LLM call, so it
does not go through llm_client.
"""

import json
import time
import urllib.request
from dataclasses import dataclass

from src import config


@dataclass(frozen=True)
class ModelPricing:
    prompt: float       # USD per input token
    completion: float   # USD per output token; reasoning tokens are billed as output


_cache: dict = {"at": None, "prices": {}}


def _list_models(url: str) -> list[dict]:
    with urllib.request.urlopen(url, timeout=config.PRICING_TIMEOUT_SECONDS) as response:
        return json.load(response)["data"]


def fetch_pricing() -> dict[str, ModelPricing]:
    """Current prices of the models the app may call (chat, judge-only, embeddings).

    Chat models come from GET /models, embedding models from GET /embeddings/models.
    """
    wanted = {*config.ALLOWED_MODELS, *config.JUDGE_ONLY_MODELS, *config.EMBEDDING_MODELS}
    models = _list_models(config.OPENROUTER_MODELS_URL) + _list_models(config.OPENROUTER_EMBEDDING_MODELS_URL)
    return {
        m["id"]: ModelPricing(
            prompt=float(m["pricing"]["prompt"]),
            # Embedding models have input tokens only.
            completion=float(m["pricing"].get("completion") or 0),
        )
        for m in models
        if m["id"] in wanted
    }


def get_model_pricing(model: str) -> ModelPricing | None:
    """Cached price for `model`, or None if prices are unavailable."""
    now = time.monotonic()
    stale = _cache["at"] is None or now - _cache["at"] > config.PRICING_CACHE_SECONDS
    if stale:
        try:
            _cache["prices"] = fetch_pricing()
            _cache["at"] = now
        except Exception:
            # Keep any old prices and retry soon, instead of on every call.
            _cache["at"] = now - config.PRICING_CACHE_SECONDS + config.PRICING_RETRY_SECONDS
    return _cache["prices"].get(model)


def calculate_cost(usage: dict, pricing: ModelPricing) -> float:
    """USD cost of one call: input tokens x input price + output tokens x output price."""
    return usage.get("prompt_tokens", 0) * pricing.prompt + usage.get("completion_tokens", 0) * pricing.completion


def per_million(price_per_token: float) -> float:
    """Prices are quoted per token by the API but read more easily per 1M tokens."""
    return price_per_token * 1_000_000
