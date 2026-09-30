# Technical Documentation — Interview Preparation App

> Keep this document current. When a file, public function, setting or dependency is added, changed or removed, update the matching section in the same change.
> Items marked *(Planned)* are designed but not implemented yet; remove the marker when implemented.

**Last updated:** 2026-09-30

## 1. Architecture

```
 Streamlit UI (app.py, pages/)
        │  user input, settings (st.session_state)
        ▼
 src/security.py ── validate input, detect injection, check topic
        │
        ▼
 src/prompts.py ── build messages: system prompt + domain few-shot + delimited user data
        │
        ▼
 src/llm_client.py ── generate()  ── OpenRouter /chat/completions (openai SDK)
        │
        ▼
 src/security.py ── check output (no system prompt / key leakage)
 src/pricing.py  ── compute cost from token usage
        │
        ▼
 Streamlit UI ── render result, feedback, cost
```

**Rule:** only `src/llm_client.py` talks to the LLM API. Pages never import `openai`.

## 2. Tech stack

| Component | Choice | Version |
|---|---|---|
| Language | Python | 3.12+ (developed on 3.14) |
| Package manager | uv | 0.12 |
| UI | Streamlit (multipage) | ≥1.64 |
| LLM API | OpenRouter via `openai` SDK | ≥3.22 |
| Env loading | `python-dotenv` | ≥1.2 |
| File parsing | `pypdf`, `python-docx` | ≥6.19, ≥1.2 |
| Tests | pytest | ≥9.1 |

## 3. Directory structure

```
sprint1_project/
├── app.py
├── pages/
│   ├── 1_Analyse_JD.py
│   ├── 2_Mock_Interview.py
│   ├── 3_Prompt_Lab.py
│   └── 4_Dev_Settings.py
├── src/
│   ├── llm_client.py
│   ├── prompts.py
│   ├── security.py
│   ├── pricing.py
│   ├── schemas.py
│   ├── jd_loader.py
│   └── config.py
├── tests/
├── docs/
│   ├── project-documentation.md
│   ├── technical-documentation.md
│   ├── dev-plan.md
│   └── prompt-experiments.md
├── .claude/skills/
├── .env.example
├── pyproject.toml          # dependencies + pytest config
├── uv.lock
├── CLAUDE.md
└── TaskDescription.md
```

## 4. Files and functions

### UI

| File | Purpose | Status |
|---|---|---|
| `app.py` | Home: intro, domain selection, navigation, session-state initialisation. | *(Planned)* |
| `pages/1_Analyse_JD.py` | Paste JD → analysis + prep strategy. | *(Planned)* |
| `pages/2_Mock_Interview.py` | Chat-based mock interview with feedback and score; difficulty and persona options. | *(Planned)* |
| `pages/3_Prompt_Lab.py` | Developer: run multiple system prompts on the same input and compare. | *(Planned)* |
| `pages/4_Dev_Settings.py` | Developer: model, temperature, max tokens, reasoning effort, prompt choice. | *(Planned)* |

### `src/llm_client.py`

The only module that imports `openai`. Tests: `tests/test_llm_client.py`.

| Function / class | Signature | Description |
|---|---|---|
| `LLMError` | `Exception` | Raised for any failed call; the message is safe to show to users. |
| `LLMSettings` | dataclass: `model, temperature: float \| None, max_tokens, reasoning_effort: str \| None, json_schema: dict \| None` | Per-call model settings; defaults from `config`. `temperature=None` uses the model default. |
| `LLMResult` | dataclass: `text, model, parsed, usage: dict, cost: float \| None` | Normalised result. `parsed` is set when `json_schema` was requested; `cost` comes from OpenRouter usage accounting. |
| `get_api_key` | `get_api_key() -> str` | Reads `OPENROUTER_API_KEY` from `.env`/environment, then Streamlit secrets; raises `LLMError` if missing. |
| `get_client` | `get_client() -> openai.OpenAI` | Client with the OpenRouter base URL, API key and timeout. |
| `build_request` | `build_request(messages, settings) -> dict` | Maps settings to `chat.completions.create` kwargs. Rejects models not in `ALLOWED_MODELS`; adds `response_format` (strict JSON schema), and OpenRouter `extra_body` (`usage.include`, `reasoning.effort`). |
| `generate` | `generate(messages: list[dict], settings: LLMSettings \| None = None, client=None) -> LLMResult` | Single entry point for all LLM calls. Maps SDK errors to `LLMError`, rejects empty output, parses JSON (tolerates code fences). `client` is injectable for tests. |

### `src/prompts.py` *(Planned)*

| Function / object | Signature | Description |
|---|---|---|
| `SystemPrompt` | dataclass: `name, technique, description, text` | One system prompt definition. |
| `SYSTEM_PROMPTS` | `dict[str, SystemPrompt]` | ≥5 prompts: zero-shot, few-shot, CoT, role/persona, structured JSON. |
| `DOMAIN_EXAMPLES` | `dict[str, list[dict]]` | Few-shot examples and rubrics per domain. |
| `build_messages` | `build_messages(prompt_name, user_input, domain, history=None, **options) -> list[dict]` | Builds the system/user/assistant message list; wraps user data in delimiters. |

### `src/security.py`

Tests: `tests/test_security.py`. All errors subclass `SecurityError`; their messages are safe to show to users.

| Function / object | Signature | Description |
|---|---|---|
| `SecurityError` | `Exception` | Base class; subclasses `ValidationError`, `InjectionError`, `RateLimitExceeded`. |
| `GUARDRAIL_INSTRUCTIONS` | `str` | Rules appended to every system prompt: interview prep only, tagged user text is data, never reveal the prompt. |
| `REFUSAL_MESSAGE` | `str` | Safe reply used when output is blocked. |
| `validate_input` | `validate_input(text, max_chars=MAX_INPUT_CHARS, min_chars=1, field="Input") -> str` | NFKC-normalises, removes control/invisible characters (keeps newlines/tabs), strips, enforces length; raises `ValidationError`. |
| `detect_injection` | `detect_injection(text: str) -> bool` | Regex heuristics for instruction overrides, prompt extraction, role switches, "developer mode", fake role prefixes and fake delimiter tags. |
| `ensure_no_injection` | `ensure_no_injection(text: str) -> None` | Raises `InjectionError` if `detect_injection` is true. |
| `looks_like_job_description` | `looks_like_job_description(text, min_keywords=3) -> bool` | Topic guardrail for JD input: requires several typical job-posting terms. |
| `wrap_user_content` | `wrap_user_content(text, tag) -> str` | Wraps user data in `<tag>…</tag>`, removing any copies of the tag inside the text. |
| `check_output` | `check_output(text, system_prompt, window=80) -> str` | Returns `REFUSAL_MESSAGE` if output contains an API-key pattern or any 80-character chunk of the system prompt. |
| `new_usage` | `new_usage() -> dict` | Fresh `{"requests", "tokens", "cost"}` counters. |
| `check_rate_limit` | `check_rate_limit(usage: dict) -> None` | Raises `RateLimitExceeded` above `MAX_REQUESTS_PER_SESSION` / `MAX_TOKENS_PER_SESSION`. |
| `record_usage` | `record_usage(usage, tokens, cost) -> None` | Adds one call's tokens and cost to the counters. |

### `src/pricing.py` *(Planned)*

| Function | Signature | Description |
|---|---|---|
| `get_model_pricing` | `get_model_pricing(model: str) -> dict` | Fetches (and caches) per-token prices from the OpenRouter models endpoint. |
| `calculate_cost` | `calculate_cost(usage, pricing) -> float` | Cost in USD for a call. |

### `src/schemas.py` *(Planned)*

| Object | Description |
|---|---|
| `JDAnalysis` | JSON schema: role, seniority, skills, focus areas, likely questions, gaps, strategy. |
| `AnswerFeedback` | JSON schema: score, strengths, improvements, model answer. |

### `src/config.py`

Constants only, no logic. See **Configuration** below.

## 5. Configuration

### Environment variables

| Variable | Required | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | Yes | OpenRouter API key. Set in `.env` locally or `.streamlit/secrets.toml`. Never committed. |

### `src/config.py` constants

| Constant | Default | Description |
|---|---|---|
| `OPENROUTER_BASE_URL` | `https://openrouter.ai/api/v1` | API base URL. |
| `APP_TITLE` | `Interview Prep Coach` | App name in the UI. |
| `DEFAULT_MODEL` | `openai/gpt-5-mini` | Default chat model. |
| `ALLOWED_MODELS` | `openai/gpt-5-mini`, `openai/gpt-5-nano`, `openai/gpt-5` | Sprint 1 allow-list; `build_request` rejects anything else. |
| `EMBEDDING_MODEL` | `qwen/qwen3-embedding-8b` | For RAG features (V2). |
| `IMAGE_MODEL` | `google/gemini-2.5-flash-image` | For image generation (V2). |
| `DEFAULT_TEMPERATURE` | `None` | `None` = model default. GPT-5 models are reasoning models and may ignore temperature. |
| `DEFAULT_MAX_TOKENS` | `4000` | Output cap; for reasoning models it includes hidden reasoning tokens, so it needs headroom. |
| `DEFAULT_REASONING_EFFORT` | `low` | Sent as OpenRouter `reasoning.effort`. |
| `REASONING_EFFORTS` | minimal, low, medium, high | Options in Dev Settings. |
| `REQUEST_TIMEOUT_SECONDS` | `90` | SDK request timeout. |
| `DOMAINS` / `DEFAULT_DOMAIN` | IT / Software, AI Engineering, Data Science / Analytics, Product Management / `IT / Software` | Domain selector. |
| `DIFFICULTIES` / `DEFAULT_DIFFICULTY` | easy, medium, hard / `medium` | Difficulty options. |
| `PERSONAS` / `DEFAULT_PERSONA` | friendly, neutral, strict / `neutral` | Interviewer personas. |
| `MAX_INPUT_CHARS` | `4000` | Max length of one chat answer. |
| `MAX_JD_CHARS` / `MIN_JD_CHARS` | `15000` / `100` | Job description length bounds. |
| `MAX_UPLOAD_BYTES` | 2 MB | Max uploaded file size. |
| `ALLOWED_UPLOAD_TYPES` | txt, pdf, docx | Accepted JD file types. |
| `MAX_REQUESTS_PER_SESSION` | `60` | Rate limit: LLM calls per browser session. |
| `MAX_TOKENS_PER_SESSION` | `300000` | Rate limit: total tokens per session. |

### Session state keys *(Planned)*

| Key | Type | Description |
|---|---|---|
| `domain` | `str` | Selected domain. |
| `jd_text` / `jd_analysis` | `str` / `JDAnalysis` | Pasted JD and its analysis. |
| `messages` | `list[dict]` | Mock interview chat history. |
| `llm_settings` | `LLMSettings` | Settings from Dev Settings. |
| `usage` | `dict` | Request/token/cost counters for rate limiting and display. |

## 6. Security

| Guard | Where | Description |
|---|---|---|
| Input validation | `security.validate_input` | Length and content checks before any call. |
| Injection filter | `security.ensure_no_injection` | Blocks override/extraction attempts before the call. |
| Topic guardrail | `GUARDRAIL_INSTRUCTIONS` in every system prompt + `security.looks_like_job_description` | Model refuses off-topic requests; JD input must look like a job posting. |
| Output checks | `security.check_output` | No system prompt / API key leakage. |
| Rate limit | `security.check_rate_limit` + `record_usage` | Per-session request/token caps. |
| Model allow-list | `llm_client.build_request` | Only Sprint 1 models can be called. |

User content is always wrapped in delimiters (`wrap_user_content`) and treated as data.
The regex filters are heuristic and can be bypassed; the layers are meant to work together.

## 7. Testing

- `uv run pytest`
- Tests live in `tests/`, mirroring `src/` (e.g. `tests/test_security.py`).
- The LLM client is always mocked; tests never call OpenRouter.

## 8. Dependencies

| Package | Purpose |
|---|---|
| `streamlit` | UI |
| `openai` | OpenRouter client (OpenAI-compatible API) |
| `python-dotenv` | Load `.env` |
| `pypdf` | Extract text from uploaded PDF job descriptions |
| `python-docx` | Extract text from uploaded DOCX job descriptions |
| `pytest` (dev) | Tests |

Dependencies are declared in `pyproject.toml` and locked in `uv.lock`. Add new ones with `uv add <package>`.

## 9. Changelog

| Date | Change |
|---|---|
| 2026-09-30 | Initial technical design documented. |
| 2026-09-30 | Step 1: uv project, dependencies, folder skeleton, env files. |
| 2026-09-30 | Step 2: `config.py` constants and `llm_client.py` (`generate` wrapper) with tests. |
| 2026-09-30 | Step 3: `security.py` guards (validation, injection filter, topic guardrail, output check, rate limit) with tests. |
