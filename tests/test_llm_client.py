from types import SimpleNamespace
from unittest.mock import MagicMock

import openai
import pytest

from src import config
from src.llm_client import LLMError, LLMSettings, build_request, embed, generate

MESSAGES = [
    {"role": "system", "content": "You are an interview coach."},
    {"role": "user", "content": "Give me one question."},
]


def fake_client(content="Hello", usage=True):
    response = SimpleNamespace(
        model="openai/gpt-5-mini",
        choices=[SimpleNamespace(message=SimpleNamespace(content=content))],
        usage=SimpleNamespace(prompt_tokens=10, completion_tokens=5, total_tokens=15, cost=0.0001)
        if usage
        else None,
    )
    client = MagicMock()
    client.chat.completions.create.return_value = response
    return client


def test_build_request_defaults():
    request = build_request(MESSAGES, LLMSettings())
    assert request["model"] == config.DEFAULT_MODEL
    assert request["max_tokens"] == config.DEFAULT_MAX_TOKENS
    assert "temperature" not in request
    assert request["extra_body"]["reasoning"] == {"effort": "low"}


def test_build_request_optional_fields():
    schema = {"name": "x", "schema": {"type": "object"}}
    request = build_request(
        MESSAGES, LLMSettings(temperature=0.2, reasoning_effort=None, json_schema=schema)
    )
    assert request["temperature"] == 0.2
    assert "reasoning" not in request["extra_body"]
    assert request["response_format"]["json_schema"]["strict"] is True


def test_build_request_seed_only_when_set():
    assert "seed" not in build_request(MESSAGES, LLMSettings())
    assert build_request(MESSAGES, LLMSettings(seed=7))["seed"] == 7


def test_build_request_rejects_unknown_model():
    with pytest.raises(LLMError):
        build_request(MESSAGES, LLMSettings(model="some/other-model"))


def test_build_request_allowed_models_widens_the_list_for_one_call():
    settings = LLMSettings(model="openai/gpt-4o", reasoning_effort=None)
    with pytest.raises(LLMError):
        build_request(MESSAGES, settings)  # default: Sprint 1 list only
    assert build_request(MESSAGES, settings, ["openai/gpt-4o"])["model"] == "openai/gpt-4o"


def test_generate_returns_text_usage_and_cost():
    result = generate(MESSAGES, client=fake_client("A question"))
    assert result.text == "A question"
    assert result.usage["total_tokens"] == 15
    assert result.cost == 0.0001
    assert result.parsed is None


def test_generate_reports_reasoning_tokens_when_present():
    client = fake_client("A question")
    client.chat.completions.create.return_value.usage.completion_tokens_details = SimpleNamespace(
        reasoning_tokens=3
    )
    assert generate(MESSAGES, client=client).usage["reasoning_tokens"] == 3
    assert "reasoning_tokens" not in generate(MESSAGES, client=fake_client()).usage


@pytest.mark.parametrize("content", ["Half an ans", ""])
def test_generate_rejects_cut_off_answer_but_keeps_usage(content):
    client = fake_client(content)
    client.chat.completions.create.return_value.choices[0].finish_reason = "length"
    with pytest.raises(LLMError) as exc:
        generate(MESSAGES, client=client)
    assert exc.value.key == "err.truncated"
    assert exc.value.usage["total_tokens"] == 15 and exc.value.cost == 0.0001


def test_generate_no_text_and_invalid_json_keep_usage():
    with pytest.raises(LLMError) as exc:
        generate(MESSAGES, client=fake_client("   "))
    assert exc.value.key == "err.no_text" and exc.value.usage["total_tokens"] == 15

    schema = {"name": "x", "schema": {"type": "object"}}
    with pytest.raises(LLMError) as exc:
        generate(MESSAGES, LLMSettings(json_schema=schema), client=fake_client("not json"))
    assert exc.value.key == "err.invalid_json" and exc.value.cost == 0.0001


def test_api_errors_carry_no_usage():
    client = MagicMock()
    client.chat.completions.create.side_effect = openai.APIConnectionError(request=MagicMock())
    with pytest.raises(LLMError) as exc:
        generate(MESSAGES, client=client)
    assert exc.value.usage is None


def test_generate_parses_json_including_code_fence():
    settings = LLMSettings(json_schema={"name": "x", "schema": {"type": "object"}})
    result = generate(MESSAGES, settings, client=fake_client('```json\n{"a": 1}\n```'))
    assert result.parsed == {"a": 1}


def test_generate_invalid_json_raises():
    settings = LLMSettings(json_schema={"name": "x", "schema": {"type": "object"}})
    with pytest.raises(LLMError):
        generate(MESSAGES, settings, client=fake_client("not json"))


def test_generate_empty_text_raises():
    with pytest.raises(LLMError):
        generate(MESSAGES, client=fake_client(""))


def test_generate_wraps_api_errors():
    client = MagicMock()
    client.chat.completions.create.side_effect = openai.APIConnectionError(request=MagicMock())
    with pytest.raises(LLMError):
        generate(MESSAGES, client=client)


def test_missing_api_key_raises(monkeypatch):
    monkeypatch.setattr("src.llm_client.load_dotenv", lambda: None)
    monkeypatch.delenv("OPENROUTER_API_KEY", raising=False)
    with pytest.raises(LLMError):
        generate(MESSAGES)


# --- Embeddings (Medium #6) -------------------------------------------------

def fake_embed_client(vectors, indexes=None, usage=True):
    indexes = indexes if indexes is not None else range(len(vectors))
    response = SimpleNamespace(
        model="qwen/qwen3-embedding-8b",
        data=[SimpleNamespace(index=i, embedding=v) for i, v in zip(indexes, vectors)],
        usage=SimpleNamespace(prompt_tokens=12, total_tokens=12, cost=1.2e-7) if usage else None,
    )
    client = MagicMock()
    client.embeddings.create.return_value = response
    return client


def test_embed_returns_vectors_usage_and_cost():
    client = fake_embed_client([[0.1, 0.2], [0.3, 0.4]])
    result = embed(["a", "b"], client=client)
    assert result.vectors == [[0.1, 0.2], [0.3, 0.4]]
    assert result.usage == {"prompt_tokens": 12, "total_tokens": 12}
    assert result.cost == 1.2e-7  # prices unavailable in tests: OpenRouter's figure
    kwargs = client.embeddings.create.call_args.kwargs
    assert kwargs["model"] == config.EMBEDDING_MODEL and kwargs["input"] == ["a", "b"]


def test_embed_restores_input_order():
    client = fake_embed_client([[2.0], [1.0]], indexes=[1, 0])
    assert embed(["first", "second"], client=client).vectors == [[1.0], [2.0]]


def test_embed_rejects_models_outside_the_embedding_list():
    with pytest.raises(LLMError, match="not on the allowed list"):
        embed(["a"], model="openai/gpt-5-mini", client=fake_embed_client([[1.0]]))


def test_embed_missing_vectors_is_a_billed_error():
    with pytest.raises(LLMError) as exc:
        embed(["a", "b"], client=fake_embed_client([[1.0]]))
    assert exc.value.usage == {"prompt_tokens": 12, "total_tokens": 12}


def test_embed_wraps_api_errors():
    client = MagicMock()
    client.embeddings.create.side_effect = openai.APIConnectionError(request=MagicMock())
    with pytest.raises(LLMError) as exc:
        embed(["a"], client=client)
    assert exc.value.usage is None
