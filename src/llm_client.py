"""The only module that talks to the LLM API (OpenRouter via the openai SDK).

Everything else calls `generate()`, so settings, cost tracking and a future
switch to LangChain all live in one place.
"""

import json
import os
from dataclasses import dataclass, field
from typing import Any

import openai
from dotenv import load_dotenv

from src import config


class LLMError(Exception):
    """A call failed; `str(error)` is safe to show to users."""


@dataclass
class LLMSettings:
    model: str = config.DEFAULT_MODEL
    temperature: float | None = config.DEFAULT_TEMPERATURE
    max_tokens: int = config.DEFAULT_MAX_TOKENS
    reasoning_effort: str | None = config.DEFAULT_REASONING_EFFORT
    # A JSON schema dict ({"name": ..., "schema": ...}) to request structured output.
    json_schema: dict | None = None


@dataclass
class LLMResult:
    text: str
    model: str
    parsed: Any = None
    usage: dict = field(default_factory=dict)
    cost: float | None = None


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
        raise LLMError(
            "No OpenRouter API key found. Add OPENROUTER_API_KEY to the .env file."
        )
    return key


def get_client() -> openai.OpenAI:
    return openai.OpenAI(
        api_key=get_api_key(),
        base_url=config.OPENROUTER_BASE_URL,
        timeout=config.REQUEST_TIMEOUT_SECONDS,
    )


def build_request(messages: list[dict], settings: LLMSettings) -> dict:
    """Translate settings into chat.completions keyword arguments."""
    if settings.model not in config.ALLOWED_MODELS:
        raise LLMError(f"Model '{settings.model}' is not on the allowed list.")

    request: dict[str, Any] = {
        "model": settings.model,
        "messages": messages,
        "max_tokens": settings.max_tokens,
    }
    if settings.temperature is not None:
        request["temperature"] = settings.temperature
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


def _parse_json(text: str) -> Any:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.removeprefix("json").strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise LLMError("The model returned invalid JSON. Please try again.") from exc


def generate(
    messages: list[dict],
    settings: LLMSettings | None = None,
    client: openai.OpenAI | None = None,
) -> LLMResult:
    """Send messages to the model and return a normalised result."""
    settings = settings or LLMSettings()
    request = build_request(messages, settings)
    client = client or get_client()

    try:
        response = client.chat.completions.create(**request)
    except openai.AuthenticationError as exc:
        raise LLMError("The OpenRouter API key was rejected. Check your .env file.") from exc
    except openai.RateLimitError as exc:
        raise LLMError("OpenRouter rate limit reached. Wait a moment and retry.") from exc
    except openai.APITimeoutError as exc:
        raise LLMError("The model took too long to respond. Please retry.") from exc
    except openai.APIError as exc:
        raise LLMError("The AI service returned an error. Please retry.") from exc

    if not response.choices:
        raise LLMError("The model returned an empty response. Please retry.")
    text = response.choices[0].message.content or ""
    if not text.strip():
        raise LLMError(
            "The model returned no text (it may have used all tokens on reasoning). "
            "Try again or raise max tokens."
        )

    usage: dict = {}
    cost = None
    if response.usage is not None:
        usage = {
            "prompt_tokens": response.usage.prompt_tokens,
            "completion_tokens": response.usage.completion_tokens,
            "total_tokens": response.usage.total_tokens,
        }
        cost = getattr(response.usage, "cost", None)

    parsed = _parse_json(text) if settings.json_schema is not None else None
    return LLMResult(
        text=text,
        model=getattr(response, "model", settings.model),
        parsed=parsed,
        usage=usage,
        cost=cost,
    )
