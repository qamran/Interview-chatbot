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
| 15 | JD RAG (embeddings, retrieval of relevant JD chunks) | Medium #6 | ✅ |
| 16 | Full chatbot polish (history, restart, export) | Hard #1 | ✅ |
| 17 | LLM-as-a-judge evaluation of prompts | Hard #5 | ✅ |

## Version 2.1 — improvements after handoff

| # | Step | Issue | Status |
|---|---|---|---|
| 18 | Formal, consistent form of address in replies (`LANGUAGE_RULE`) | #22 | ✅ |
| 19 | `combined` prompt (JSON + few-shot + persona), live before/after check, made the default | #21 | ✅ |
| 20 | Collapsible, numbered page sections; the plan is step 3; analysis collapses 1 and 2 and opens 3 | #23 | ✅ |
| 21 | Spinner dialog blocks the page during analysis and interview calls | #24 | ✅ |
| 22 | Locked placeholders for 3 and 4, Prompt lab as section 5 | #25 | ✅ |
| 23 | ~~Section links / sticky top bar~~ — tried and removed (not clean); language stays in the sidebar | #26 | ✖ not planned |

## Notes

- Tests never call OpenRouter; the LLM client is mocked.
- Live testing requires `OPENROUTER_API_KEY` in `.env` (user adds it).

## Next up (handoff, 2026-10-03; updated 2026-10-05)

All required tasks, all in-scope optional tasks and the bonus target are done. Every task is a GitHub issue (#1–#20, all closed) with "What to build" and acceptance criteria, linked to its commits with `Refs #n` / `Closes #n` (history was rewritten on 2026-10-02 to add the links).

Done on 2026-10-02:
- #17 Medium #6 finished (live retrieval check recorded).
- #18 End-to-end live smoke test recorded in `docs/prompt-experiments.md`.
- #19 Off-topic interview messages are politely refused (`off_topic` schema field, not counted as an answer); live check recorded.
- #20 `README.md` and `docs/presentation-guide.md` (demo script, talking points per grading criterion, likely questions).
- The demo was rehearsed once against the real app with a script (Streamlit AppTest, real API calls, $0.022): every step worked.

### What to do next

1. **User:** rehearse the demo in the browser (`docs/presentation-guide.md`); check by hand that the retrieved JD passages expander shows under interview replies in developer mode (the scripted run couldn't see it inside chat messages).
2. ~~Combine techniques~~ — done 2026-10-05 (#21): new `combined` prompt, now the default; live check in `prompt-experiments.md`. Follow-up: a second, mid-quality few-shot example to calibrate its scores (it gave 5/10 where the others gave 4/10).
3. ~~German "du" / "Sie" mix~~ — done 2026-10-05 (#22): formal-address rule in `LANGUAGE_RULE`, verified live.
4. Optional: Easy #1 (AI critique of the solution) as cheap reflection evidence; Medium #5 (jailbreak results in Excel) is not in the scope list.
5. Not recommended: LangChain (Hard #2), image generation (Medium #8), new domains.

### Hard #5 follow-ups (optional, not started)

- The judge is `google/gemini-3.8-flash` (judge-only; `openai/gpt-5` and `openai/gpt-4o` are blocked by the account's OpenRouter guardrail, `gpt-4o-mini` scored everything 5/5). It ranks structure like the human review but is milder. Ideas: pairwise comparison, yes/no checklist criteria (some checkable in code), a stricter rubric.
- Judging the interview feedback (fixed question + mid-quality answer) is not built; the judge only scores JD analyses.
- A guardrail-blocked model shows the generic API error; a specific message would need an `err.*` key for OpenRouter's 404.

### Medium #6 follow-ups (optional, not started)

- With a normal-length JD, 3 chunks and top-3 return the whole JD, so retrieval only reorders it. Smaller chunks (≈250 characters) and top-2 would make it selective; not tested yet.

### Working agreements

- One step per approval: do the step, report, then wait. Commit and push are their own step.
- Live experiments cost cents, but every live run needs the user's OK first.
- `tests/conftest.py` blocks the pricing endpoint; tests must never hit the network.
- Stage only the files that belong to the change being committed.
- Every piece of work starts with a GitHub issue (`gh issue create`) with "What to build" and "Acceptance criteria" (checklist). Commits end with `Refs #n` or `Closes #n` before the `Co-Authored-By` line; tick the issue's boxes when closing it.
- Live-run scripts must not import other scripts that make API calls (an import re-ran the smoke test once and doubled the cost).
