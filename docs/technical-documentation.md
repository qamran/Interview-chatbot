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

### `src/llm_client.py` *(Planned)*

| Function / class | Signature | Description |
|---|---|---|
| `LLMSettings` | dataclass: `model, temperature, max_tokens, reasoning_effort, response_format` | Per-call model settings. |
| `LLMResult` | dataclass: `text, parsed, usage, cost, model` | Normalised result of a call. |
| `generate` | `generate(messages: list[dict], settings: LLMSettings) -> LLMResult` | Single entry point for all LLM calls; applies security checks and cost calculation. |
| `get_client` | `get_client() -> OpenAI` | Creates the OpenAI client with the OpenRouter base URL and API key. |

### `src/prompts.py` *(Planned)*

| Function / object | Signature | Description |
|---|---|---|
| `SystemPrompt` | dataclass: `name, technique, description, text` | One system prompt definition. |
| `SYSTEM_PROMPTS` | `dict[str, SystemPrompt]` | ≥5 prompts: zero-shot, few-shot, CoT, role/persona, structured JSON. |
| `DOMAIN_EXAMPLES` | `dict[str, list[dict]]` | Few-shot examples and rubrics per domain. |
| `build_messages` | `build_messages(prompt_name, user_input, domain, history=None, **options) -> list[dict]` | Builds the system/user/assistant message list; wraps user data in delimiters. |

### `src/security.py` *(Planned)*

| Function | Signature | Description |
|---|---|---|
| `validate_input` | `validate_input(text: str, max_chars: int) -> str` | Non-empty, length limit, strips control characters; raises `ValidationError`. |
| `detect_injection` | `detect_injection(text: str) -> bool` | Heuristic detection of instruction overrides and system-prompt extraction. |
| `check_topic` | `check_topic(text: str) -> bool` | Rejects requests unrelated to interview preparation. |
| `check_output` | `check_output(text: str, system_prompt: str) -> str` | Blocks output that leaks the system prompt or secrets. |
| `check_rate_limit` | `check_rate_limit(session_state) -> None` | Caps requests and tokens per session. |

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

### `src/config.py` *(Planned)*

See **Configuration** below.

## 5. Configuration

### Environment variables

| Variable | Required | Description |
|---|---|---|
| `OPENROUTER_API_KEY` | Yes | OpenRouter API key. Set in `.env` locally or `.streamlit/secrets.toml`. Never committed. |

### `src/config.py` constants *(Planned)*

| Constant | Default | Description |
|---|---|---|
| `OPENROUTER_BASE_URL` | `https://openrouter.ai/api/v1` | API base URL. |
| `DEFAULT_MODEL` | `openai/gpt-5-mini` | Default chat model. |
| `ALLOWED_MODELS` | `gpt-5-mini`, `gpt-5-nano`, `gpt-5` (`openai/` prefix) | Sprint 1 allow-list. |
| `EMBEDDING_MODEL` | `qwen/qwen3-embedding-8b` | For RAG features. |
| `IMAGE_MODEL` | `google/gemini-2.5-flash-image` | For image generation. |
| `DEFAULT_TEMPERATURE` | TBD | Default sampling temperature. |
| `DEFAULT_MAX_TOKENS` | TBD | Default output token cap. |
| `DOMAINS` | IT / Software, AI Engineering, Data Science / Analytics, Product Management | Domain selector options. |
| `DIFFICULTIES` | easy, medium, hard | Difficulty options. |
| `PERSONAS` | strict, neutral, friendly | Interviewer personas. |
| `MAX_INPUT_CHARS` | TBD | Max user input length. |
| `MAX_JD_CHARS` | TBD | Max job description length. |
| `MAX_REQUESTS_PER_SESSION` | TBD | Rate limit. |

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
| Injection filter | `security.detect_injection` | Blocks override/extraction attempts. |
| Topic guardrail | system prompts + `security.check_topic` | Interview prep only. |
| Output checks | `security.check_output` | No system prompt / key leakage. |
| Rate limit | `security.check_rate_limit` | Per-session request/token caps. |

User content is always wrapped in delimiters and treated as data.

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
