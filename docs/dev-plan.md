# Development Plan

> Status: ⬜ Not started · 🟨 In progress · ✅ Done
> Each step ends with tests passing, docs updated, and a commit + push to `master`.

## Version 1 — all required tasks

V1 scope: domain selection → JD (paste or upload) analysis → prep strategy → mock interview chat with feedback, ≥5 system prompts, 4 security guards, developer tools (settings, Prompt lab). Steps 6–8 originally built separate pages; step 11 converted them to a single page.

| # | Step | Deliverables | Covers | Status |
|---|---|---|---|---|
| 1 | Project setup | `uv init`, dependencies, folder skeleton, `.env.example`, `.env` skeleton, `.gitignore` check | — | ✅ |
| 2 | Config + LLM client | `src/config.py`, `src/llm_client.py` (`LLMSettings`, `LLMResult`, `generate`), tests with mocked SDK | Req #3 | ✅ |
| 3 | Security guards | `src/security.py`: input validation, injection filter, topic guardrail, output check, rate limit; tests | Req #5 | ✅ |
| 4 | Prompts + schemas | `src/prompts.py`: 5 system prompts (zero-shot, few-shot, CoT, role/persona, structured JSON), 4 domains' examples, `build_messages`; `src/schemas.py`; tests | Req #4 | ✅ |
| 5 | JD file loading | `src/jd_loader.py`: .txt / .pdf / .docx parsing with type and size checks; tests | Req #5 (file validation) | ✅ |
| 6 | Home + Analyse JD page | `src/interview.py` service layer, `src/ui.py`, `app.py` (navigation, session state), `app_pages/home.py`, `app_pages/analyse_jd.py` (paste/upload → analysis + strategy) | Req #1, #2 | ✅ |
| 7 | Mock Interview page | `app_pages/mock_interview.py`: chat interview (technical, behavioural STAR, questions to ask), feedback + score per answer | Req #1, #2 | ✅ |
| 8 | Developer pages | `app_pages/dev_settings.py` (model, temperature, max tokens, reasoning effort, prompt), `app_pages/prompt_lab.py` (compare prompts side by side), AppTest UI tests | Req #4 | ✅ |
| 9 | V1 QA + release | Full test run, app boot smoke test, docs review, `docs/prompt-experiments.md` template, tag `v1.0` | All | ✅ |

## Version 1.1 — user requests

| # | Step | Deliverables | Status |
|---|---|---|---|
| 11 | Single-page website | `sections/` render functions on one page; developer settings in the sidebar behind Developer mode; Prompt lab in developer mode; `app_pages/` removed; tests and docs | ✅ |
| 10 | Language support | Selector on every page (en, de, fr, es, ur, ar); all UI text via `src/i18n.py`; AI responses in the selected language regardless of JD language; translated errors and JSON renderers; multilingual JD check; tests | ✅ |

## Version 2 — optional tasks (after V1 testing)

| # | Step | Covers | Status |
|---|---|---|---|
| 10 | Difficulty levels + interviewer personas | Easy #4, #7 | ✅ |
| 11 | Settings comparison experiment (temperature / max tokens / reasoning effort) | Easy #8 | ✅ |
| 12 | Full settings UI (incl. seed), clean dev/user separation | Medium #1, #9 | ✅ |
| 13 | Structured JSON outputs (≥2 formats) rendered in UI; JSON prompt is the default | Medium #2 | ✅ |
| 14 | Prompt price calculation from OpenRouter models endpoint | Medium #3 | ✅ |
| 15 | JD RAG (embeddings, retrieval of relevant JD chunks) | Medium #6 | ⬜ |
| 16 | Full chatbot polish (history, restart, export) | Hard #1 | ✅ |
| 17 | LLM-as-a-judge evaluation of prompts | Hard #5 | 🟨 |

## Notes

- Tests never call OpenRouter; the LLM client is mocked.
- Live testing requires `OPENROUTER_API_KEY` in `.env` (user adds it).

## Next up (handoff, 2026-10-01)

All required tasks and the bonus target are done. Two optional tasks remain; do them in this order.

### 1. Hard #5 — LLM-as-a-judge (step 17)

- No new dependencies; builds directly on `docs/prompt-experiments.md`.
- Idea: a judge system prompt scores outputs against a rubric (e.g. relevance, depth, structure, feedback quality) and returns JSON (score + reason per criterion). Reuse the experiment setup: same backend JD, the fixed interview question and mid-quality answer, all 5 techniques.
- Goal: replace the single-reviewer 1–5 scores in `docs/prompt-experiments.md` with judge scores over several runs (use the sidebar **seed** for repeatability), and optionally add a "Judge" option to the Prompt lab.
- Judge calls go through `generate()` like every other call (security, cost tracking). Consider a different allowed model as judge (e.g. `openai/gpt-5`) to reduce self-preference bias, and say so in the docs.

### 2. Medium #6 — JD field / RAG (step 15)

- Needs **new dependencies** (embeddings client, possibly LangChain and/or a vector store). Get the user's approval and present options with trade-offs **before writing any code**.
- Embedding models allowed: `qwen/qwen3-embedding-8b` (default), `openai/text-embedding-3-small`, `openai/text-embedding-3-large`. LangChain is only allowed for RAG / Hard #2 (see `CLAUDE.md`).
- Must stay a single-page app; all embedding calls go through `src/llm_client.py`.

### Working agreements

- One step per approval: do the step, report, then wait. Commit and push are their own step.
- Live experiments cost cents, but every live run needs the user's OK first.
- `tests/conftest.py` blocks the pricing endpoint; tests must never hit the network.
- Stage only the files that belong to the change being committed.
