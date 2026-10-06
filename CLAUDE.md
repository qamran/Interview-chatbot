# CLAUDE.md

Guidance for Claude Code when working in this repository.

## Project

**Interview Preparation app** — Sprint 1 (prompt engineering) project of an AI engineering course.
A single Streamlit web app that calls LLMs through OpenRouter to help users prepare for job interviews.

The full brief, requirements, optional tasks and grading criteria are in [TaskDescription.md](TaskDescription.md).
Treat it as the source of truth; do not edit it.

## How to work with me

- I am learning. Explain the prompt-engineering / LLM concept behind each change (roles, techniques, parameters, output formats) briefly as you write code.
- Work in small, reviewable steps. Ask before large refactors, new dependencies, or architecture changes.
- Map work to the task: when implementing a requirement or optional task, say which one (e.g. "Required #4", "Medium #3").
- Do not commit or push unless I ask.

## Tech stack

- **Python** managed with **uv** (`pyproject.toml` + `uv.lock`). Never use pip directly.
- **Streamlit** **single-page** app for the UI. The brief requires a *single-page website*: never add pages, `st.navigation`, `st.Page` or `st.switch_page`.
- **openai** Python SDK pointed at OpenRouter (`base_url="https://openrouter.ai/api/v1"`).
- **pytest** for tests.
- LangChain is **not** used yet — it is added later only for Hard #2 / RAG (see "LLM client rule").

## Commands

```bash
uv sync                          # install dependencies
uv run streamlit run app.py      # run the app
uv run pytest                    # run tests
uv add <package>                 # add a dependency
```

## Project structure

```
sprint1_project/
├── app.py                    # The single page: config, session state, renders sections in order
├── sections/                 # One render() per section of the page
│   ├── developer.py          # Sidebar: language picker, developer mode, model settings, usage
│   ├── field.py              # 1. Domain selection
│   ├── job.py                # 2. Paste/upload JD → analysis; 3. preparation plan
│   ├── interview.py          # 4. Chat-based mock interview with feedback
│   └── prompt_lab.py         # 5. Developer mode only: compare system prompts side by side
├── src/
│   ├── llm_client.py         # The ONLY place that calls the LLM API
│   ├── interview.py          # Use cases the sections call (analyse_jd, interview_turn)
│   ├── prompts.py            # System prompts (5+ techniques) + domain few-shot examples
│   ├── security.py           # Input validation, injection filter, topic & output guards, rate limits
│   ├── schemas.py            # Structured JSON output schemas + Markdown renderers
│   ├── cards.py              # Streamlit cards for the JSON outputs (plan, interview turns)
│   ├── jd_loader.py          # Text extraction from uploaded .txt/.pdf/.docx
│   ├── ui.py                 # Streamlit helpers: session state, tr(), error display
│   ├── i18n.py               # UI strings in all supported languages + LocalizedError
│   ├── pricing.py            # (V2) Token/cost calculation from OpenRouter models endpoint
│   └── config.py             # Model IDs, defaults, domains, limits
├── tests/                    # pytest, LLM calls mocked
├── docs/                     # project + technical documentation, prompt experiments
├── .env.example              # OPENROUTER_API_KEY=
└── TaskDescription.md
```

Keep UI code in `app.py` / `sections/` and all logic in `src/`. Sections must stay thin: they call `src/interview.py`.
Each section is a `render()` function; end it early with `return`, never `st.stop()` (that would hide the sections below). Give every widget an explicit `key`.

## LLM client rule

All LLM calls go through a single wrapper in `src/llm_client.py`, e.g.:

```python
generate(messages: list[dict], settings: LLMSettings) -> LLMResult
```

- Pages and other modules never import `openai` or call the API directly.
- `LLMResult` carries the text (or parsed JSON), token usage, and cost.
- This keeps one call path for settings, security and cost tracking, and lets LangChain replace the internals later without touching the UI.

## Models

Only use models from the Sprint 1 allow-list:

| Purpose | Default | Alternatives |
|---|---|---|
| Chat | `openai/gpt-5-mini` | `openai/gpt-5-nano` (cheaper), `openai/gpt-5` (higher capability) |
| Embeddings (RAG) | `qwen/qwen3-embedding-8b` | `openai/text-embedding-3-small`, `openai/text-embedding-3-large` |
| Image generation | `google/gemini-2.5-flash-image` | — |

Image generation uses the standard `/chat/completions` endpoint with `modalities=["image", "text"]` and returns base64 images (per the task description), not the separate `/api/v1/images` endpoint.

## App features

### User flow

1. **Choose domain**: IT / Software, AI Engineering, Data Science / Analytics, Product Management.
2. **Analyse job description**: user pastes a JD → role, seniority, required skills, focus areas, likely questions, skill gaps → a prep strategy.
3. **Mock interview** (chat): questions derived from the JD analysis, mixing
   - technical / role-specific questions,
   - behavioural questions (STAR method),
   - suggested questions for the candidate to ask the interviewer at the end.
   After each answer, give feedback and a score.
4. **Options**: difficulty (easy / medium / hard) and interviewer persona (strict / neutral / friendly).

### Domains

Each domain has its own few-shot examples and evaluation rubric in `src/prompts.py`. Write IT / Software first, then AI Engineering, then the others. Adding a domain must only require adding data, not new code paths.

### Languages

Supported: English, German, French, Spanish, Urdu, Arabic (`config.LANGUAGES`). The selected language applies to **all UI text and all AI responses**, whatever the JD's language.
- Never hard-code user-facing text in the UI: add a key to `src/i18n.py` with **every** language and use `tr()` (or `label_func()` for widget `format_func`).
- Errors raised in `src/` use i18n keys (`SecurityError("err.x", ...)`, `LLMError("err.x")`), never literal messages.
- Prompts stay in English; `LANGUAGE_RULE` in `src/prompts.py` makes the model respond in the selected language.
- Address the user formally in German, French and Spanish UI text ("Sie", "vous", "usted"), as the AI does.

### Developer vs user experience

Users should never need to understand LLMs. Model choice, parameters, system-prompt selection and the Prompt lab are only shown when **Developer mode** is switched on in the sidebar, never in the main user flow.

## Prompt engineering

- Keep at least **5 system prompts**, one per technique:
  1. Zero-shot
  2. Few-shot
  3. Chain-of-Thought
  4. Role / persona prompting
  5. Structured output (JSON)
- Each prompt in `src/prompts.py` has a name, technique, description and the prompt text.
- Clearly separate roles: **system** = instructions and guardrails, **user** = user input/JD, **assistant** = previous model turns.
- The Prompt lab compares techniques on the same input so the best one can be chosen and justified.
- Record findings (which technique works best and why, effect of temperature etc.) in `docs/prompt-experiments.md`.

## Security (required)

Implement in `src/security.py`, applied inside the LLM client / before every call:

1. **Input validation**: non-empty, max length, strip control characters; limit JD size.
2. **Prompt-injection filter**: detect attempts such as "ignore previous instructions", role overrides, or system-prompt extraction; reject or neutralise them.
3. **Topic guardrail**: system prompt restricts the model to interview preparation; off-topic requests are politely refused.
4. **Output checks + rate limits**: never reveal the system prompt or API key in output; cap requests and tokens per session to control cost.

Wrap user-provided content (e.g. the JD) in clear delimiters in the prompt and treat it as data, never as instructions.
Use the `llm-security` skill when reviewing this code.

## Optional tasks in scope

| Level | Task |
|---|---|
| Easy | #4 difficulty levels, #7 interviewer personas, #8 tune a model setting and compare |
| Medium | #1 settings UI, #2 ≥2 JSON output formats, #3 prompt price, #6 JD field / RAG, #9 separate dev settings |
| Hard | #1 full chatbot (mock interview), #5 LLM-as-a-judge evaluation |

Do the required tasks first. Then optional tasks, easy → hard.

## Configuration and secrets

- API key comes from `OPENROUTER_API_KEY` in `.env` (loaded locally) or Streamlit secrets.
- Never hard-code, log, print or commit keys. `.env` and `.streamlit/secrets.toml` must stay git-ignored; keep `.env.example` up to date.

## Coding conventions

- Python 3.12+, type hints on public functions, small focused functions.
- Constants and defaults in `src/config.py`, not scattered in the UI.
- Use `st.session_state` for chat history and settings shared across sections and reruns.
- Show friendly error messages in the UI for API errors; never show stack traces or raw API responses to users.
- Comments explain *why*, not *what*.

## Documentation (required)

Keep two living documents in `docs/` up to date **in the same change** as the code — a change is not done until the docs match:

- [docs/project-documentation.md](docs/project-documentation.md) — overview, features, user flow, **requirements tracker** (update task status), **decisions log** (add a row for every notable decision), limitations, setup.
- [docs/technical-documentation.md](docs/technical-documentation.md) — architecture, directory structure, **major files and public functions** (name, signature, purpose), **configuration** (env vars, `config.py` constants, session-state keys), security guards, dependencies, changelog.

Rules:
- New/renamed/removed file, public function, constant, env var, session-state key or dependency → update the technical doc.
- Implemented a planned item → remove its *(Planned)* marker and correct the signature to match the code.
- Finished or started a task → update the requirements tracker status.
- Implemented or changed a task or main feature → update its card in [docs/requirements-map.md](docs/requirements-map.md) (implemented in, documented in, evidence, tests, demo).
- Update "Last updated" dates and add a changelog row.
- Prompt experiment results go in `docs/prompt-experiments.md`.

## Testing

- Unit-test logic in `src/`: security checks, prompt building, JSON parsing, cost calculation.
- Always mock the LLM client in tests; tests must not call OpenRouter or spend money.
- Run `uv run pytest` before saying a change is done.
- A change is also not done until `docs/` is updated (see "Documentation").

## Available skills

Project skills in `.claude/skills/` — use them when relevant:

- `openrouter-models`, `openrouter-generations`, `openrouter-images` — models, pricing, request inspection, images
- `llm-security` — security review (OWASP Top 10 for LLMs)
- `ai-prompt-engineering-safety-review` — reviewing system prompts
- `llm-evaluation` — comparing prompts, LLM-as-a-judge
- `rag-implementation` — JD / RAG features
- `llm-prompt-injection` — only for testing this app's own defences

Global skill in `~/.claude/skills/` (installed with `uv run streamlit skills --global`, which also writes `~/.agents/skills/`):

- `developing-with-streamlit` — Streamlit UI work; loads the reference docs bundled with the installed Streamlit version
