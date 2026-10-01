"""The only module that talks to the LLM API (OpenRouter via the openai SDK).

Everything else calls `generate()` (chat) or `embed()` (embeddings), so
settings, cost tracking and a future switch to LangChain all live in one place.
"""

import json
import os
from contextlib import contextmanager
from dataclasses import dataclass, field
from typing import Any

import openai
from dotenv import load_dotenv

from src import config
from src.i18n import LocalizedError
from src.pricing import calculate_cost, get_model_pricing


class LLMError(LocalizedError):
    """A call failed; the message is safe to show to users.

    `usage` / `cost` are set when the failure came after a billed response
    (cut off, no text, invalid JSON), so the caller can still count it.
    """

    usage: dict | None = None
    cost: float | None = None


def _billed_error(key: str, usage: dict, cost: float | None) -> LLMError:
    error = LLMError(key)
    error.usage, error.cost = usage, cost
    return error


@dataclass
class LLMSettings:
    model: str = config.DEFAULT_MODEL
    temperature: float | None = config.DEFAULT_TEMPERATURE
    max_tokens: int = config.DEFAULT_MAX_TOKENS
    reasoning_effort: str | None = config.DEFAULT_REASONING_EFFORT
    seed: int | None = config.DEFAULT_SEED
    # A JSON schema dict ({"name": ..., "schema": ...}) to request structured output.
    json_schema: dict | None = None


@dataclass
class LLMResult:
    text: str
    model: str
    parsed: Any = None
    usage: dict = field(default_factory=dict)
    cost: float | None = None           # calculated from tokens x live prices
    reported_cost: float | None = None  # OpenRouter's own figure, kept to cross-check


def get_api_key() -> str:
    load_dotenv()
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    if not key:
        try:
            import streamlit as st

            key = str(st.secrets.get("OPENROUTER_API_KEY", "")).strip()
        except Exception:
            key = ""
    if not key:
        raise LLMError("err.no_key")
    return key


def get_client() -> openai.OpenAI:
    return openai.OpenAI(
        api_key=get_api_key(),
        base_url=config.OPENROUTER_BASE_URL,
        timeout=config.REQUEST_TIMEOUT_SECONDS,
    )


def build_request(
    messages: list[dict], settings: LLMSettings, allowed_models: list[str] | None = None
) -> dict:
    """Translate settings into chat.completions keyword arguments.

    `allowed_models` widens the allow-list for one call path (the judge);
    by default only the Sprint 1 models are accepted.
    """
    if settings.model not in (allowed_models or config.ALLOWED_MODELS):
        raise LLMError("err.model_not_allowed", model=settings.model)

    request: dict[str, Any] = {
        "model": settings.model,
        "messages": messages,
        "max_tokens": settings.max_tokens,
    }
    if settings.temperature is not None:
        request["temperature"] = settings.temperature
    if settings.seed is not None:
        request["seed"] = settings.seed
    if settings.json_schema is not None:
        request["response_format"] = {
            "type": "json_schema",
            "json_schema": {**settings.json_schema, "strict": True},
        }
    # OpenRouter-specific fields go through extra_body.
    extra_body: dict[str, Any] = {"usage": {"include": True}}
    if settings.reasoning_effort:
        extra_body["reasoning"] = {"effort": settings.reasoning_effort}
    request["extra_body"] = extra_body
    return request


def _read_usage(response) -> tuple[dict, float | None]:
    if response.usage is None:
        return {}, None
    usage = {
        "prompt_tokens": response.usage.prompt_tokens,
        "completion_tokens": response.usage.completion_tokens,
        "total_tokens": response.usage.total_tokens,
    }
    # Hidden "thinking" tokens are billed as output but never shown, so
    # report them separately to explain what reasoning effort costs.
    details = getattr(response.usage, "completion_tokens_details", None)
    reasoning = getattr(details, "reasoning_tokens", None)
    if reasoning is not None:
        usage["reasoning_tokens"] = reasoning
    return usage, getattr(response.usage, "cost", None)


def _cost(usage: dict, model: str, reported: float | None) -> float | None:
    """Our own calculation from live prices (Medium #3); OpenRouter's figure if prices are unavailable."""
    pricing = get_model_pricing(model)
    if pricing is None or not usage:
        return reported
    return calculate_cost(usage, pricing)


def _parse_json(text: str) -> Any:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.removeprefix("json").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise LLMError("err.invalid_json") from exc


@contextmanager
def _api_errors():
    """Map SDK errors to LLMError keys, the same way for every endpoint."""
    try:
        yield
    except openai.AuthenticationError as exc:
        raise LLMError("err.auth") from exc
    except openai.RateLimitError as exc:
        raise LLMError("err.rate_limit") from exc
    except openai.APITimeoutError as exc:
        raise LLMError("err.timeout") from exc
    except openai.APIError as exc:
        raise LLMError("err.api") from exc


def generate(
    messages: list[dict],
    settings: LLMSettings | None = None,
    client: openai.OpenAI | None = None,
    allowed_models: list[str] | None = None,
) -> LLMResult:
    """Send messages to the model and return a normalised result."""
    settings = settings or LLMSettings()
    request = build_request(messages, settings, allowed_models)
    client = client or get_client()

    with _api_errors():
        response = client.chat.completions.create(**request)

    usage, reported_cost = _read_usage(response)
    cost = _cost(usage, settings.model, reported_cost)
    if not response.choices:
        raise _billed_error("err.empty_response", usage, cost)
    choice = response.choices[0]
    text = choice.message.content or ""
    # "length" = stopped at max_tokens. Reasoning tokens count toward that
    # cap, so the visible answer can be cut off or missing entirely; a
    # half answer would look complete, so treat it as a failure.
    if getattr(choice, "finish_reason", None) == "length":
        raise _billed_error("err.truncated", usage, cost)
    if not text.strip():
        raise _billed_error("err.no_text", usage, cost)

    try:
        parsed = _parse_json(text) if settings.json_schema is not None else None
    except LLMError as exc:
        raise _billed_error(exc.key, usage, cost) from exc
    return LLMResult(
        text=text,
        model=getattr(response, "model", settings.model),
        parsed=parsed,
        usage=usage,
        cost=cost,
        reported_cost=reported_cost,
    )


@dataclass
class EmbedResult:
    vectors: list[list[float]]   # one vector per input text, in input order
    model: str
    usage: dict = field(default_factory=dict)
    cost: float | None = None


def embed(
    texts: list[str],
    model: str = config.EMBEDDING_MODEL,
    client: openai.OpenAI | None = None,
) -> EmbedResult:
    """Turn texts into embedding vectors (Medium #6).

    An embedding is a list of numbers that places a text by meaning, so texts
    about the same topic get similar vectors. Embeddings bill input tokens only.
    """
    if model not in config.EMBEDDING_MODELS:
        raise LLMError("err.model_not_allowed", model=model)
    client = client or get_client()

    with _api_errors():
        response = client.embeddings.create(model=model, input=texts, extra_body={"usage": {"include": True}})

    usage, reported_cost = {}, None
    if response.usage is not None:
        usage = {"prompt_tokens": response.usage.prompt_tokens, "total_tokens": response.usage.total_tokens}
        reported_cost = getattr(response.usage, "cost", None)
    cost = _cost(usage, model, reported_cost)
    # Sort by index: the API does not promise to return vectors in input order.
    data = sorted(response.data or [], key=lambda item: item.index)
    if len(data) != len(texts):
        raise _billed_error("err.empty_response", usage, cost)
    return EmbedResult(
        vectors=[list(item.embedding) for item in data],
        model=getattr(response, "model", model),
        usage=usage,
        cost=cost,
    )
