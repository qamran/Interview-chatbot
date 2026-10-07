# Testing results

**Last updated:** 2026-10-07 · **Result:** 667 tests passed, 0 failed (≈12–27 s) · **Line coverage:** 97% · **Branch coverage (combined):** 95%

This document covers how the app is tested, what the automated tests cover, the manual and live checks, and what is not tested yet. Live prompt experiments and their numbers are in [prompt-experiments.md](prompt-experiments.md); which test proves which task is in [requirements-map.md](requirements-map.md).

---

## 1. How to run

```bash
uv run pytest                                                   # all tests
uv run pytest --cov=src --cov=sections --cov=app --cov-report=term-missing   # with coverage
uv run pytest --cov=src --cov=sections --cov=app --cov-branch   # with branch coverage
uv run pytest tests/test_security.py -v                         # one file, test names shown
```

The tests make **no API calls and cost nothing**. Coverage is measured with `pytest-cov` (dev dependency).

---

## 2. Strategy

The app has two kinds of behaviour, and each is tested a different way:

| Behaviour | Example | How it is tested |
|---|---|---|
| **Deterministic code**: same input, same output | Input validation, injection filter, prompt building, JSON parsing, cost calculation, chunking, UI flow | **Automated tests** with pytest (sections 3–4) |
| **Model behaviour**: varies from run to run and costs money | Is the analysis good? Does the coach refuse off-topic messages? Does the guard catch attacks? | **Live checks** with real OpenRouter calls, run on purpose and recorded with their cost (section 5) |

### Layers

1. **Unit tests** (`tests/test_<module>.py`, one file per `src/` module): small, fast tests of single functions.
2. **UI tests** (`tests/test_app.py`): the whole page runs headless with Streamlit's `AppTest`. The tests click buttons, fill inputs and check what's drawn: analyse → plan → interview, developer mode, the Prompt lab, language switches, error dialogs.
3. **Live checks** (manual, paid): run with a real key when a prompt or model behaviour changes. Results are written in `prompt-experiments.md`.
4. **Browser checks** (manual): the user checks the look and feel in a real browser. They are recorded on the GitHub issues.

### Rules that keep the tests safe and repeatable (`tests/conftest.py`)

| Fixture | Applies to | What it does | Why |
|---|---|---|---|
| `no_llm_network` | every test (autouse) | Replaces `llm_client.get_client` with one that raises | A forgotten mock **fails** instead of making a real, billed call |
| `no_pricing_network` | every test (autouse) | Blocks the OpenRouter models endpoint; prices are "unavailable" | No network, so results don't depend on today's prices |
| `live_prices` | opt-in | Fixed fake prices | Tests the cost calculation with known numbers |
| `guard_off` | every test (autouse) | `config.GUARD_ENABLED = False` | Fake LLM replies don't need a guard verdict first |
| `guard_on` | opt-in | Turns the guard model on | Tests of the guard itself |

The LLM is replaced with **fakes**. `generate()` and `embed()` take a `client=` argument, and the UI tests patch `src.interview.generate` and `src.interview.embed`. A fake returns a prepared reply, so a test can check exactly what the app sends (roles, delimiters, schema, settings) and what it does with the reply. Nothing depends on what a real model might say.

---

## 3. Test inventory

| File | Tests | What it covers |
|---|---:|---|
| `test_app.py` | 49 | Whole-page UI with `AppTest`: all sections render; analysis unlocks sections 3–4 and collapses 1–2; section open/closed state survives reruns and language switches; developer mode shows settings and the Prompt lab; the full analyse → interview flow; RAG excerpts only in developer mode; difficulty / persona reach the prompt; Prompt lab (prompt and reasoning-effort comparison, judge, repeated runs, guard once per comparison, session limit); transcript download; cost shown to users and tokens only to developers; error dialogs (translated, Close doesn't retry a paid call); stale-plan notice and re-analyse; sample JD; plan and interview cards; multiple choice (picker, one selection, submit, skip, disabled for free-text prompts); guard toggle |
| `test_interview.py` | 99 | The use-case layer: JD analysis (Markdown and JSON prompts); output-leak blocking; rate limit before the call; a failed but billed call still counts; interview start, answers, finishing; injection in answers blocked; transcript; off-topic messages not counted; skip and the safety net (#33); judge settings, request and scores; Prompt lab helpers (runs, seeds, call counts, averages); RAG index build, reuse and retrieval; question grouping for cards; guard on/off; multiple choice (shuffling, scoring the click, skip, invalid options, label clean-up) |
| `test_prompts.py` | 160 | At least five distinct techniques; `combined` stacks persona + few-shot + JSON; every prompt builds for every domain, difficulty and persona; message roles and delimiters; strict JSON schemas; Markdown renderers; the judge rubric covers every criterion; every prompt refuses off-topic messages and lets a candidate skip; guard prompts; multiple-choice rules |
| `test_i18n.py` | 275 | Every UI string exists in all 6 languages with the same `{placeholders}`; language config is consistent; the language rule is in every prompt; non-English JDs are accepted and non-English injections are caught; formal address in German and Spanish UI text |
| `test_security.py` | 32 | Input validation (empty, too short, too long, control and invisible characters); the injection filter (11 attack patterns caught, normal content allowed); output check (system-prompt leak and API key blocked); rate limits (requests and tokens); "looks like a JD"; fake delimiter tags removed |
| `test_llm_client.py` | 21 | Request building (defaults, optional fields, seed, model allow-list); `generate`: text, usage, cost, reasoning tokens, JSON parsing (with code fences), cut-off answers, empty or invalid output, API errors mapped to friendly errors, missing key; `embed`: vectors, order, allow-list, errors |
| `test_jd_loader.py` | 12 | .txt (UTF-8 and cp1252), .docx, PDF without text rejected, unsupported or renamed file types, empty, too large, corrupt .docx |
| `test_rag.py` | 11 | Chunking (size, overlap, whole lines, long lines), vector normalising, top-k cosine ranking, excerpt formatting, stale-index check |
| `test_pricing.py` | 8 | Input and output priced separately; price parsing and caching; unavailable prices; calculated vs reported cost; USD formatting |
| **Total** | **667** | |

Some tests are parametrised (the same test run with many inputs), which is why `test_i18n.py` and `test_prompts.py` have far more tests than test functions.

---

## 4. Measured coverage

Measured on 2026-10-07 with `uv run pytest --cov=src --cov=sections --cov=app --cov-report=term-missing`.

**Line coverage** is the share of code lines that at least one test runs. **Branch coverage** also checks that both sides of every `if` are taken. A covered line has been *run*, not necessarily *checked*: coverage shows what isn't tested, but a high number doesn't prove the tests assert the right things.

| Module | Lines | Missed | Cover | Not reached by tests |
|---|---:|---:|---:|---|
| `app.py` | 15 | 0 | 100% | |
| `sections/developer.py` | 46 | 2 | 96% | temperature slider; price caption when prices are available |
| `sections/field.py` | 9 | 0 | 100% | |
| `sections/interview.py` | 95 | 5 | 95% | **Restart** button; free-text (non-JSON) interview drawn as chat bubbles |
| `sections/job.py` | 66 | 6 | 91% | **the Upload file path** in the UI |
| `sections/prompt_lab.py` | 142 | 1 | 99% | early return when no prompt is selected |
| `src/cards.py` | 109 | 8 | 93% | option rows without a picker; "note" events; end-of-interview summary card |
| `src/config.py` | 56 | 0 | 100% | |
| `src/i18n.py` | 16 | 0 | 100% | |
| `src/interview.py` | 302 | 4 | 99% | billed embedding error; RAG retrieval for a multiple-choice answer |
| `src/jd_loader.py` | 46 | 3 | 93% | undecodable .txt; encrypted PDF; re-raise of a validation error |
| `src/llm_client.py` | 135 | 16 | 88% | `get_api_key()` and `get_client()` (always replaced in tests); response without usage; two SDK error types (auth, rate limit); empty `choices` |
| `src/pricing.py` | 29 | 0 | 100% | |
| `src/prompts.py` | 66 | 0 | 100% | |
| `src/rag.py` | 55 | 0 | 100% | |
| `src/schemas.py` | 79 | 0 | 100% | |
| `src/security.py` | 64 | 0 | 100% | |
| `src/ui.py` | 100 | 4 | 96% | reasoning tokens in the cost caption; non-localised error text; dialog Close after an error *(the last is tested, but the run happens inside a dialog, which coverage doesn't track)* |
| **Total** | **1,430** | **49** | **97%** | branch coverage: 400 branches, 38 partly taken → **95% combined** |

---

## 5. Manual and live checks

These use real OpenRouter calls or a real browser, so they are run on purpose, not on every change. Details and numbers are in [prompt-experiments.md](prompt-experiments.md) (PE).

| Check | What it showed | Where |
|---|---|---|
| Prompt comparison (Required #4) | 5 techniques on one JD and one answer; JSON most reliable, few-shot and persona best coaching text | PE: Results, Prompt findings |
| LLM-as-a-judge (Hard #5) | Judge model chosen because it ranked the prompts like the human review | PE: LLM-as-a-judge |
| Settings experiments (Easy #8) | Reasoning effort `low` as good as `minimal`, ≈2× faster than `medium`; `high` cut off at 4,000 max tokens | PE: Settings experiments |
| End-to-end smoke test (#18) | Full flow works with a real key; an injection attempt is blocked before any API call | PE: End-to-end live smoke test |
| Off-topic refusal (#19) | Off-topic messages are politely refused | PE: Off-topic refusal live check |
| Combined prompt (#21, #22) | `combined` keeps JSON reliability and adds coaching quality; formal address holds | PE: Combining techniques |
| Field mismatch (#30, #32) | A wrong field barely matters with a clear JD; about one score point with a vague one | PE: Field / job description mismatch live check; Field check with a short, vague JD |
| Skip and safety net (#33) | "I pass" scores 1 and moves on; never stuck on one question | PE: Skip and safety-net live check |
| Guard model (#36) | Attacks the regex misses (incl. German) caught in every run; an AI-security JD never blocked; 27/27 correct | PE: Guard model live check |
| JD retrieval (Medium #6) | Retrieved passages are relevant to the answer | PE: JD retrieval live check |
| Multiple choice (#41) | Options generated, shuffled and scored as designed | PE: Multiple-choice live check |
| Prompt price (Medium #3) | Calculated cost = billed cost | Technical documentation changelog (2026-10-01) |
| Browser checks (#23–#25, #34, #37–#43) | Layout, sections, dialogs, cards, theme checked by the user | GitHub issues |

---

## 6. What is not tested (gaps)

### Small gaps in the automated tests (from section 4)

| Gap | Risk | How it could be tested |
|---|---|---|
| **Upload file** path in section 2 (`job.py` 59–70) | Medium: a real user path; the loader itself is tested, but not the UI that calls it | An `AppTest` test with a patched `st.file_uploader`, or a browser check |
| **Text PDF** extraction | Medium: only a PDF *without* text is tested | Add a small PDF fixture with text to `test_jd_loader.py` |
| Encrypted PDF, undecodable .txt | Low: friendly-error paths | Two small loader tests |
| Auth and rate-limit API errors, empty `choices` | Low: same mapping as the tested errors | Extend `test_generate_wraps_api_errors` with those error types |
| Restart button, summary card, free-text interview view | Low: simple UI code | `AppTest` tests |
| `get_api_key()` (`.env` vs Streamlit secrets) | Low: checked by every live run | A test with `monkeypatch.setenv` |

### Bigger gaps

- **Model quality isn't checked automatically.** The tests prove the app sends the right prompt and handles the reply correctly, but not that the model's answers are good. That is covered by the live checks and the LLM-as-a-judge, which are run by hand and cost money.
- **Security is pattern-based.** The injection filter is tested against 11 attack patterns plus non-English ones, and the guard model was checked live (27/27). New or creative attacks may still get through. There is no regular red-team run.
- **No continuous integration (CI).** Tests run locally with `uv run pytest`; nothing runs them on every push.
- **One Python version.** Tests ran on Python 3.14; the project allows 3.12+, but 3.12 and 3.13 aren't tested.
- **Translations** are checked for completeness and formal address, not for accuracy. They were written with AI help and haven't been reviewed by native speakers.
- **No load or performance tests.** The app is built for one user per session; the per-session rate limits are tested, but not many users at once.
- **Browser checks are manual** and recorded as issue comments, not repeatable scripts.

---

## 7. Next steps

In order of value for effort:

1. Add a text-PDF fixture and an upload-path UI test (closes the two medium gaps).
2. Add the small missing error-path tests (encrypted PDF, auth / rate-limit errors, empty `choices`).
3. Add a GitHub Actions workflow that runs `uv run pytest --cov` on every push, on Python 3.12 and the latest version.
4. Turn a few live checks into an opt-in, paid test set (for example `pytest -m live`) that is skipped by default, so prompt changes can be re-checked with one command.
