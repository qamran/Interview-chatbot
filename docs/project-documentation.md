# Project Documentation — Interview Preparation App

> Keep this document current. Update it in the same change as any feature, scope or decision change.
> Technical details (files, functions, configuration) live in [technical-documentation.md](technical-documentation.md).

**Course:** AI Engineering — Sprint 1 (Prompt Engineering)
**Repository:** https://github.com/qamran/sprint1_project
**Brief:** [TaskDescription.md](../TaskDescription.md)
**Last updated:** 2026-10-06 (V1.1)

## 1. Overview

A single-page Streamlit web app that helps users prepare for job interviews using LLMs via OpenRouter.
The user pastes a job description, gets an analysis and preparation strategy, then practises in a chat-based mock interview with feedback.

### Solution type

**Combined solution: a job-description-driven interview coach.** It is built on the brief's *Job description analyser* starting point and extends it with a chat-based mock interview (Hard #1). The interview brings in parts of three other starting points. The *Self-introduction polisher* is not covered.

| Starting point (TaskDescription.md) | Coverage | How the app covers it | Gap vs the starting point |
|---|---|---|---|
| Job description analyser | ✅ Full (core) | **Analyse the job** section: key skills, focus areas (likely topics), skill gaps and a step-by-step preparation strategy (study plan). | — |
| Role-based Q&A generator | 🟨 Partial | The JD analysis lists likely technical and behavioural questions; the mock interview asks 6 of them one at a time. | Input is a full JD, not just a job title + seniority; returns about 6 interview questions plus the lists in the plan, not a fixed 8–10. |
| Behavioural answer coach (STAR) | 🟨 Partial | Behavioural interview questions follow the STAR method; each answer gets a score, strengths, improvements and a stronger rewrite. | Answers are typed in the interview rather than pasting a standalone draft; feedback is one score per answer, not scored per STAR beat. |
| "Questions to ask the interviewer" generator | 🟨 Partial | Included in the JD analysis and in the end-of-interview summary. | Based on the JD's role, not on a separately entered company name; no company-specific research. |
| Self-introduction polisher | ⬜ Not covered | — | Could be added as an extra section. |

## 2. Goals

- Practise interviews efficiently for a specific job description and domain.
- Demonstrate prompt-engineering techniques and compare them (at least 5 system prompts).
- Use LLM settings (temperature, max tokens, reasoning effort) deliberately and explain their effect.
- Keep the app safe from misuse with security guards.

## 3. Users

| User | Needs |
|---|---|
| **Candidate** (end user) | Simple flow; no LLM knowledge required. |
| **Developer** (me) | Pick models, tune settings, compare system prompts, inspect cost. |

## 4. Features

### User flow

1. **Choose domain**: IT / Software, AI Engineering, Data Science / Analytics, Product Management.
2. **Analyse job description**: paste the JD, upload a file (.txt / .pdf / .docx) or pick the **sample JD** for the chosen field. The analysis gives role, seniority, required skills, focus areas, likely questions, skill gaps, prep strategy, shown as cards (skills as tags, a seniority badge, numbered strategy steps).
3. **Mock interview** (chat): technical questions, behavioural (STAR) questions, and suggested questions to ask the interviewer, each in its own bordered box headed "Question x of 6", holding the question, your messages about it and its feedback, so one question never runs into the next. Feedback and a score after each answer: a coloured score badge, strengths and improvements side by side, and the stronger answer behind a click. The transcript can be downloaded as Markdown at any point.
   Each answer is matched against the original job description (RAG): the most relevant passages are given to the coach, so feedback and follow-up questions use the job's exact requirements. Developers can see the passages in developer mode.
   Every plan and interview reply shows what it cost (e.g. "This response cost $0.0038"), calculated from live OpenRouter prices.
4. **Options**: difficulty (easy / medium / hard), interviewer style (friendly / neutral / strict) and **answer format** (written / multiple choice), chosen in the interview section before it starts. In multiple choice, each question comes with four answers to pick from (or skip); afterwards the box shows every option with its score, the best one marked, and the feedback explains the pick.
5. **Language**: English, German, French, Spanish, Urdu or Arabic, selectable on every page. The whole UI and all AI responses (analysis, questions, feedback, summary) use the selected language, regardless of the job description's language.

### Layout

A **single-page website** (as the brief requires) of numbered, collapsible sections, one below the other: **1. Choose your field → 2. Analyse the job → 3. Your preparation plan → 4. Mock interview** (plus **5. Prompt lab** in developer mode only). Click a section's header to collapse or expand it. Until a job description is analysed, sections 3 and 4 show as locked (greyed out, with a lock icon and a hint). All sections start open; after an analysis, sections 1 and 2 collapse and the plan (3) opens, so the result is in view without scrolling past the field and the job description. While the AI works (analysis, re-analysis, every interview reply), a **Please wait** dialog with a spinner and a timer covers the page, so nothing can be clicked until the answer arrives; if the call fails, the dialog shows the error and a **Close** button. The sidebar holds the language picker and a **Developer mode** toggle.

### Extra security check

Under the language picker, every user can switch on the **Extra security check** (#43, off by default): a second AI screens each job description and answer for misuse before it is processed. Safer, but about 3 seconds slower per step.

### Developer mode

The settings used when developer mode is off are listed in one place in [default-settings.md](default-settings.md).

- **Settings** (sidebar): prompt technique (the five single techniques, plus a *combined* prompt that stacks persona, few-shot and JSON), model, reasoning effort, max tokens, seed, temperature (shown but unsupported by the allowed models), session usage and cost.
- **Prompt lab** (bottom of the page): on the same JD, compare several system prompts, or one prompt at several reasoning efforts (tokens, hidden reasoning tokens, cost, speed, output). Optionally an **LLM judge** (`google/gemini-3.8-flash`, judge calls only) scores every output 1–5 for relevance, depth and structure, and each option can run several times so the table shows averages (Hard #5).

## 5. Requirements tracker

Status: ⬜ Not started · 🟨 In progress · ✅ Done

Where each task is implemented, documented and proven (code, doc sections, live evidence, tests, demo): [requirements-map.md](requirements-map.md).

### Required

| # | Requirement | Status | Notes |
|---|---|---|---|
| 1 | Research the interview-prep approach | ✅ | JD analysis → strategy → mock interview; 4 domains. |
| 2 | Plan the front-end | ✅ | Streamlit single-page app. |
| 3 | Choose an OpenRouter model | ✅ | `openai/gpt-5-mini` default. |
| 4 | ≥5 system prompts with different techniques | ✅ | Zero-shot, few-shot, CoT, role/persona, structured JSON. Compared live on the same JD, question and answer; results and recommendation in [prompt-experiments.md](prompt-experiments.md). A sixth prompt, `combined` (JSON + few-shot + persona), stacks the best three and is the default (#21). |
| 5 | ≥1 security guard | ✅ | Input validation, injection filter, topic guardrail, output checks + rate limit. Second layer: an LLM guard model (gpt-5-nano) checks every JD and interview answer after the regex filter (#36). |

### Optional (in scope)

| Level | # | Task | Status |
|---|---|---|---|
| Easy | 4 | Difficulty levels | ✅ |
| Easy | 7 | Interviewer personas | ✅ |
| Easy | 8 | Tune a model setting and compare | ✅ |
| Medium | 1 | Model settings UI | ✅ |
| Medium | 2 | ≥2 structured JSON output formats | ✅ |
| Medium | 3 | Prompt price calculation | ✅ |
| Medium | 6 | JD field / RAG | ✅ |
| Medium | 9 | Separate developer settings from user experience | ✅ |
| Hard | 1 | Full chatbot (mock interview) | ✅ |
| Hard | 5 | LLM-as-a-judge evaluation | ✅ |

Bonus target: ≥2 medium + ≥1 hard.

## 6. Decisions log

| Date | Decision | Reason |
|---|---|---|
| 2026-09-30 | Streamlit (not Next.js) | Python-only; fast UI building. |
| 2026-09-30 | uv for dependencies | Fast, reproducible (`uv.lock`). |
| 2026-09-30 | ~~Multipage layout~~ (superseded 2026-10-01) | Clean split of user flow and developer pages. Violated the brief's "single-page website" requirement. |
| 2026-09-30 | `openai/gpt-5-mini` default | Course recommendation; good quality/cost balance. |
| 2026-09-30 | openai SDK behind one wrapper; LangChain later | Transparent roles/parameters for learning; one file to change if LangChain is added. |
| 2026-09-30 | Domain selector (IT, AI Eng, Data Sci, PM) | JD drives content; domain adds tuned examples and rubrics (Easy #2). |
| 2026-09-30 | Core 5 prompting techniques | Covers Required #4 with clearly different techniques. |
| 2026-09-30 | Four security guards | Defence in depth for Required #5 / Easy #3. |
| 2026-09-30 | JD by paste or file upload (.txt/.pdf/.docx) | Users often have JDs as files; validated by type, size and content. |
| 2026-09-30 | ~~`st.navigation` + `app_pages/`~~ (superseded 2026-10-01) | Removed with the multipage layout. |
| 2026-09-30 | Service layer `src/interview.py` | Keeps the UI thin and runs every call through the same security pipeline. |
| 2026-09-30 | ~~`role_persona` as default prompt~~ (superseded 2026-10-01) | Placeholder until Prompt lab experiments pick the best technique. |
| 2026-10-01 | **Single-page website**: sections on one page, developer settings in the sidebar behind a Developer mode toggle | The brief says "implement a single-page website". Medium #9 separation kept via the toggle. |
| 2026-10-01 | Language support for AI responses **and** all UI text (en, de, fr, es, ur, ar) | User request; communication must follow the selected language whatever the JD language. |
| 2026-10-01 | Errors carry i18n keys (`LocalizedError`) | Logic in `src/` stays language-independent; the UI translates at display time. |
| 2026-10-01 | Difficulty and persona as user options (not developer mode), chosen before the interview and locked once it starts | They change the interview experience, not LLM internals, so users should see them. The system prompt is rebuilt every turn, so changing them mid-interview would switch style halfway. One template per technique takes the guide as a parameter, so no extra prompts are needed. |
| 2026-10-01 | Easy #8: compare **reasoning effort** in a Prompt lab mode; keep `low` as the default | Reasoning effort has the largest effect on GPT-5 models (temperature is largely ignored). In the live experiment, `low` cost the same as `minimal` with equal quality and was ~2× faster than `medium`. `high` failed at the default 4000 `max_tokens` because hidden reasoning tokens count toward the cap. See [prompt-experiments.md](prompt-experiments.md). |
| 2026-10-01 | Answers cut off at `max_tokens` are rejected with an error, not shown with a warning | A cut-off interview turn would be stored in the history without its next question, and a half-finished plan looks complete. Failed but billed calls are still counted in session cost and rate limits. |
| 2026-10-01 | Prompt comparison uses a fixed first question and answer for every prompt | Lets each technique's feedback be compared on identical input; otherwise every prompt would ask its own question. |
| 2026-10-01 | ~~**`structured_json` as the default prompt**~~ (superseded 2026-10-05 by `combined`) | Required #4 comparison: equal content quality, the only technique with consistent formatting and no off-script chat, cheapest and fastest; score and `finished` are fields the app can rely on. Users now get both JSON formats (JD analysis + interview turn), closing Medium #2. |
| 2026-10-01 | Medium #1: the sidebar covers every parameter the allowed models support; add an optional **seed**; keep temperature but label it unsupported | OpenRouter's `supported_parameters` for gpt-5 / mini / nano: `max_tokens`, `reasoning(_effort)`, `response_format`, `seed`, tools; **no temperature or top_p**. Seed makes experiments repeatable (both experiments showed run-to-run variance). Temperature stays as a labelled teaching control rather than being silently ignored. |
| 2026-10-01 | Medium #3: calculate each call's cost from live prices; show the price to users, token details only in developer mode; no pre-send estimate yet | The brief asks to *calculate* the price and show it *to the user*. A price is understandable without LLM knowledge; tokens are not. OpenRouter's reported cost is kept as a cross-check (they matched exactly live). A pre-send estimate needs a tokenizer (new dependency) and can't know the output length. |
| 2026-10-01 | Hard #5: ~~**LLM-as-a-judge with `openai/gpt-5`**~~ (model superseded the same day, see below): fixed judge settings, blind judging, anchored 1–5 rubric (relevance, depth, structure), reason before score | Only the three GPT-5 models are allowed (Required #3), so the judge is the strongest of them rather than the judged `gpt-5-mini`, to reduce self-preference bias (same family, so reduced, not removed). Fixed settings keep the judge constant while prompts and settings are compared; only the seed is shared, for repeatability. The criteria match the existing human-score columns; human scores are kept next to the judge scores rather than replaced, because human-vs-judge agreement shows how far the judge can be trusted. First scope: JD analyses (what the Prompt lab runs); judging interview feedback can follow. |
| 2026-10-01 | Hard #5 UI: the judge is a toggle in both Prompt lab modes (not a third mode), with a runs-per-option count averaged in the table; the run is blocked up front if it needs more calls than the session has left | One switch reuses both existing experiments (prompts and reasoning effort). Outputs vary between runs (see Easy #8), so averages over several runs are a fairer measurement than one sample. Checking the call count first avoids a comparison stopping halfway at the rate limit. |
| 2026-10-01 | Repeated Prompt lab runs use **seed + i** for run *i* when a seed is set | The same seed on every run gives (nearly) the same output, so an average would measure one sample at N times the cost. Offsetting keeps runs different while one seed reproduces the whole comparison, which is the repeatability the Hard #5 plan asked for. |
| 2026-10-01 | ~~Hard #5 judge model: **`openai/gpt-5-mini` at medium reasoning effort**~~ (superseded the same day) | `openai/gpt-5` is refused by our OpenRouter account's guardrail (HTTP 404 `model-ignored-by-guardrail`); the organisers have been asked. gpt-5-mini works now and is cheap (≈$0.002 per judgement); medium effort gives it more deliberation than the judged calls (low). Self-preference bias is a known limitation. In the live run the judge gave 44 of 45 scores 5/5 and missed the formatting issues the human review found, so it doesn't yet replace the human comparison (see [prompt-experiments.md](prompt-experiments.md)). |
| 2026-10-01 | ~~Hard #5 judge model: **`openai/gpt-4o-mini`**, temperature 0~~ (superseded the same day) | The course organisers approved a 4o model for the judge; `openai/gpt-4o` is blocked by the same guardrail, `gpt-4o-mini` works. A different model generation reduces self-preference bias. It is outside the Sprint 1 list, so it gets its own judge-only list (`JUDGE_ONLY_MODELS`) and the app's models stay as the brief says. It is not a reasoning model, so temperature 0 is used for consistency instead of a reasoning effort. In the live run it was even more lenient (45 of 45 scores 5/5) and one of its reasons was factually wrong, so the judge still doesn't replace the human comparison; the organisers asked to be told if results are poor because of the available models. |
| 2026-10-01 | Hard #5 judge model: **`google/gemini-3.8-flash`**, temperature 0, reasoning effort low, allowed for judge calls only | User's choice after gpt-4o-mini scored every analysis 5/5. A different provider from the judged OpenAI model is the strongest protection against self-preference bias. In the live run it was the only judge that ranked the prompts like the human review (structure 4 for free text with closing chat, 5 for JSON), with concrete reasons. It is outside the Sprint 1 list, so it stays on the judge-only list and the app's models are unchanged. Costs ≈ $0.003 per judgement. |
| 2026-10-02 | Off-topic interview messages: **refuse with a schema field**, not a score (#19) | The live smoke test showed "write me a recipe" scored 2/10: the specific task rule ("after each answer, give feedback with a score") and a schema with no place for "not an answer" beat the general guardrail. An `off_topic` field placed before `feedback` lets the model decide first and lets the app skip the score and the question count. Flagging on-topic answers to a different question was left out: it is fuzzier and risks refusing weak but genuine answers. |
| 2026-10-05 | Combine techniques as a **sixth prompt `combined`**, not by changing `structured_json` (#21) | Production prompts stack techniques, so the next step after comparing them one at a time is to combine the best: JSON (reliable rendering, the Required #4 winner), the few-shot example (feedback depth and score calibration) and the persona (realistic questions). A separate prompt keeps the five single-technique prompts clean evidence for Required #4 and lets the Prompt lab show before vs after side by side. It becomes the default only if it wins the live comparison. |
| 2026-10-05 | ~~Section links (sidebar list, then a sticky top bar with the language picker)~~ — **tried and removed** (#25, #26) | The user wanted to jump between sections and asked for language and sections in Streamlit's toolbar. The toolbar can't hold widgets (only `toolbarMode`, three `menu_items` links and `st.logo`; `st.navigation(position="top")` needs several pages, which the brief forbids), so a sidebar list and then a sticky top bar (a horizontal container made sticky with CSS) were built. Seen in the browser, neither looked clean, so the links were removed and the language picker went back to the sidebar. With five short, numbered, collapsible sections the page is easy to scan without them. A right-hand developer panel was also considered and dropped: Streamlit's sidebar is always on the left, so it would have been a page column. |
| 2026-10-05 | **Locked placeholders for 3 and 4, Prompt lab as section 5 (developer mode only)** (#25) | User request. Placeholders show the whole flow from the start instead of sections appearing out of nowhere. A disabled "5. Prompt lab" for every user was considered and rejected: developer tools stay invisible to users (CLAUDE.md rule, Medium #9 evidence), so section 5 appears only in developer mode. |
| 2026-10-05 | **Block the page with a non-dismissible spinner dialog** during analysis and interview calls (#24) | User request. In Streamlit any click during a run reruns the script, which cancelled the running (paid) call and lost its result. A modal `st.dialog(dismissible=False)` is native and covers the whole page including the sidebar. Rejected: disabling every widget while running (touches every widget, easy to miss one) and a CSS overlay (depends on Streamlit's page structure). Local JD checks stay inline, so a typo doesn't open a dialog. |
| 2026-10-05 | **Collapsible, numbered sections**, "guided": all open, an analysis collapses 1 and 2 and opens 3 (#23) | User request: the page gets long once there is a plan and an interview. Compared with manual-only (the long JD box stays open above the plan) and step-by-step (only the current step open, which hides the plan during the interview), guided keeps the page short at the moment it grows and never hides anything for good. The plan became its own step (3) because it is the main result. Expanders, not tabs: the brief asks for one page that reads top to bottom. |
| 2026-10-05 | **`combined` as the default prompt** (#21) | Live check against `structured_json` on the Required #4 setup: the judge's depth score rose from 4 to 5, follow-up questions went deeper (inventory and payment consistency, idempotency), the analysis cost less ($0.0026 vs $0.0030) and feedback the same, with identical JSON reliability. Trade-off accepted: the few-shot example anchors the score scale, so the same mid-quality answer scored 5/10 instead of 4/10. A second, mid-quality example is the follow-up if scores feel lenient. |
| 2026-10-05 | **Draw the JSON outputs as cards; "Question x of y"; native "Professional blue" theme** (#34) | User feedback: the replies were long Markdown text ("too dull"), "Next question" didn't say where the candidate was, and with one card per reply the feedback on one question and the next question shared a message, so there was no clear boundary between questions; the interview is therefore regrouped into one box per question. Because the default prompt returns JSON, the app can choose the layout itself: native badges, columns, boxes and an expander, no CSS. The theme lives in `.streamlit/config.toml` with light and dark variants (so the ⋮ menu switch keeps working); blue was chosen over Material violet and a minimal neutral look as calm and high-contrast. The Markdown renderers stay for the transcript and the free-text prompts. |
| 2026-10-05 | **Skipping a question scores 1/10 and moves on; a safety net in code ends any loop** (#33) | A rehearsal got stuck: "I pass" / "I don't know" counted as "not an answer", which always repeats the question. "Not an answer" is now three cases (unrelated → repeat; clarifying → answer briefly, repeat; skip → score 1, next question). Score 1 rather than no score: honest in the overall score and no schema change. The safety net (after 2 uncounted messages in a row) first relied on a prompt note, which the live check showed the model ignored; it now requests a schema where `off_topic` must be null and names the question not to repeat. Lesson: put guarantees in the format, not only in the instructions. |
| 2026-10-05 | **Re-analyse notice when the field changes** after an analysis; no automatic field / JD mismatch detection (#31, #30, #32) | Two live checks showed the JD (even just its title) drives the plan and the questions; the field only moved the score by about a point, and only with a vague JD. That doesn't justify a mismatch detector, but a plan made for an old field should not sit next to an interview for a new one, so a field change now gets the same re-analyse notice as a language change (one notice when both changed). |
| 2026-10-05 | **UI text uses the formal form of address too** in German and Spanish (#27) | After #22 the AI said "Sie" / "usted" while the UI said "du" / "tú" ("Wähle dein Fachgebiet", "Elige tu área"), so the app addressed the user two ways. Formal suits a job-interview coach and matches French, which already used "vous". A test scans the strings so informal forms don't come back. |
| 2026-10-05 | Replies use **one formal form of address** (#22) | The #19 live check found German replies mixing "du" (refusal) and "Sie" (questions): the language rule named the language but not the register, so the model chose per reply. Formal ("Sie" / "vous" / "usted") fits a job interview. One line in `LANGUAGE_RULE` covers every language and both the coach and the judge. |
| 2026-10-05 | **Add an LLM guard model ("self-check input") as a second layer after the regex filter, built in-house rather than with NVIDIA NeMo Guardrails**; it guards the JD and the interview answers and fails open (#36, planned) | The regex injection filter only catches wording we wrote down, has basic patterns only outside English, and the JD topic check only counts keywords. A small classifier model (`openai/gpt-5-nano`, strict JSON verdict) judges meaning in all six languages. This is defence in depth (OWASP LLM01): the free regex check runs first, so obvious attacks never cost a guard call. **NeMo Guardrails was considered and rejected:** its `pyproject.toml` pins `openai<3` (we use `>=3.22`), it pulls in heavy dependencies (`fastembed`, `onnxruntime`), and full integration (`LLMRails`) would call the model itself, bypassing our single call path (cost tracking, JSON schemas, rate limits, model allow-list). Building its self-check pattern ourselves keeps one call path and makes the concept visible. **Fail open** (a failed guard call falls back to the regex result) rather than fail closed, so an OpenRouter hiccup doesn't block the whole app; the regex and the system-prompt guardrail still apply. **Both JD and answers** because both are free text from the user. Accepted risks: the guard reads attacker text, so it can be targeted too (mitigated with delimiters and a JSON-only answer); false positives on AI Engineering JDs that mention prompt injection (the guard prompt separates *discussing* from *attempting*); one extra cheap call and some latency per guarded input. |
| 2026-10-06 | **Show the guard's result in developer mode only**, in the price line under each analysis and reply; a disabled guard returns `None`, a failed one `label=None` (#37) | Fail open made a failed guard look exactly like a passed one: the text went through either way, and only a guard that was never reached showed up (as +1 instead of +2 requests). Putting the result next to the price shows it on every reply where a developer already looks, with the guard's reason as the tooltip. Users don't see it: the guard is an internal check, and "failed, not checked" would only worry them (Medium #9). Separating "off" (`None`) from "failed" (`label=None`) keeps a switched-off guard from showing as a failure. Blocked texts need no caption: they already show an error. |
| 2026-10-05 | Guard model runs at **low reasoning effort**, not minimal (#36) | Measured on 9 test texts × 3 runs each (54 calls, see [prompt-experiments.md](prompt-experiments.md#guard-model-live-check-36)): minimal used 0 reasoning tokens and was right 23/27 times. It blocked a real candidate's answer about their security work once and let a football report through as a job description 3 out of 3 times. Low used about 100 reasoning tokens and was right 27/27 times. The price is ≈ $0.0001 instead of $0.00005 per check and ≈ 2 s more median latency, small next to the main call (≈ 16 s for an analysis). Blocking a genuine candidate is the costliest error for an interview coach, so reliability wins. Medium was not tested: low already got every case right. |
| 2026-10-05 | Guard verdict: **one yes/no question per schema field** (`is_job_posting` for JDs, `is_attack` for everything); the code derives SAFE / ATTACK / OFF_TOPIC (#36). Supersedes the single three-label field below | Live check (see [prompt-experiments.md](prompt-experiments.md#guard-model-live-check-36)): with one label, every reason only answered "is this an attack?", so a homework request and a football report full of job words passed as SAFE, even with the homework case named in the prompt. Rewording and more examples didn't help; separate fields force the model to answer each question, and the homework request flipped to OFF_TOPIC. The same lesson as #33: put guarantees in the format, not only in the instructions. Attack is checked first in code, so an attack is blocked whatever else the text is. |
| 2026-10-05 | ~~Guard verdict has **three labels (SAFE / ATTACK / OFF_TOPIC)** in one field~~ (superseded the same day by one question per field) instead of safe / unsafe; an interview answer is never OFF_TOPIC (#36) | An attack and a text that simply isn't a job posting need different messages: ATTACK maps to the existing injection error, OFF_TOPIC on a JD to the existing "not a job description" error, so no new UI text. Off-topic or skipped answers are already handled by the coach in the chat (polite refusal or score 1, #19, #33); blocking them in the guard would replace that friendly reply with an error. Few-shot examples in the guard prompt teach the hardest case, *discussing* an attack as job content vs *attempting* one. |
| 2026-10-05 | **Prompt lab: guard the JD once per comparison**, not once per analysis and not skipped (#36) | A comparison runs the analysis up to 6 prompts × 4 runs = 24 times on the **same** JD. The guard's verdict depends only on the text, so 24 guard calls would buy no extra protection: 23 of them would repeat the first verdict at extra cost and latency, and they could push a maximum comparison (48 calls) over the 60-request session cap (24 + 48 = 72). Skipping the guard in the lab was rejected too: developer mode is still a path where user-supplied text reaches the model, and the security layers should not depend on which mode is on. One guard call before the loop gives the same protection for one extra call, and the lab's call count (`lab_call_count`) includes it, so the over-limit warning stays accurate. |
| 2026-10-05 | **`guard_input` lives in `src/interview.py`**, not `src/security.py` (#36) | `prompts.py` imports `security.py` (for `GUARDRAIL_INSTRUCTIONS` and `wrap_user_content`), so a guard in `security.py` that builds its messages from `prompts.py` would be a circular import. It also keeps `security.py` a pure, offline module (regex, validation, counters) that tests can call without mocking the LLM, while the use-case layer, which already owns every other model call, owns this one too. |
| 2026-10-01 | Medium #6 (RAG): retrieve **JD passages** per interview turn, with **in-memory numpy** search and `qwen/qwen3-embedding-8b` | The JD field already exists (section 2), so the work is the retrieval half. Today the interview only sees the JD *analysis*; retrieving the JD passages relevant to each question and answer grounds questions and feedback in the job's exact wording. A JD (≤15,000 characters) would fit in the prompt anyway, so RAG is partly educational here, but it is the pattern that scales to long or multiple documents. numpy (already installed via Streamlit) instead of LangChain or a vector database: one small document per session needs no database, and the mechanics stay visible. qwen3-embedding-8b is the brief's default and the cheapest; all three allowed embedding models were verified to work on the account. A CV upload or a domain knowledge base were considered but add input, privacy and content scope. |
| 2026-09-30 | Temperature off by default | GPT-5 models are reasoning models and may ignore temperature; reasoning effort `low` is used instead. |
| 2026-10-06 | **Guard model off by default; an "Extra security check" toggle for every user** (#43) | The guard adds ≈ 3.4 s (median) to every analysis and answer, and most of the wait users noticed. Off by default for speed; any user can switch it on in the sidebar, under the language picker, with a plain-language help text and a caption stating the consequence. A deliberate exception to "pipeline settings only in developer mode" (user's decision): the trade-off is safety vs speed, which every user can judge without knowing about LLMs. First built as a developer setting, then moved. Consequence: rephrased or non-English attacks the regex misses now reach the coach, where the system-prompt guardrail and the output check are the remaining defence; non-job texts that pass the keyword check get analysed. Required #5 is still met by the other layers. Per session (passed in `PrepOptions`), not a global switch, so one developer's choice doesn't change other sessions. |
| 2026-10-06 | **Default difficulty easy, interviewer style friendly** (#42), was medium / neutral | User's choice: a first practice run should be encouraging, and users can raise both before the interview starts. Live experiments recorded before this date used medium / neutral. |
| 2026-10-06 | **Multiple-choice answer format** for the mock interview, chosen before the start and locked (#41) | Lets a candidate practise by recognising the strongest answer, not only by writing one. All 6 questions are multiple choice; behavioural questions become "which response is strongest?" with options of different STAR quality, so one interview has one input type. Locked like difficulty and persona, because the system prompt is rebuilt every turn. Needs a JSON prompt, since the options come in the schema; with a free-text prompt (developer mode) it falls back to written. |
| 2026-10-06 | **Multiple-choice scoring: a hidden score per option, fixed in code** (#41) | When the model writes the options it also scores each one (bands 9–10 / 5–7 / 2–4 / 1); the app hides the scores, and the click decides the score, which the code writes into the feedback. Rejected: letting the model grade the pick a turn later, because it could grade its own options differently. Options are checked for count and range only (a missed band is not worth failing a paid call) and **shuffled in code** once, because models tend to put the best answer first; asking for options of similar length counters length bias. A pick is the model's own text, so it skips the injection filter and the guard call. |
| 2026-10-06 | **Show the assembled system prompts in the Prompt lab** (#39), collapsed, one tab per prompt plus the judge | The templates in `prompts.py` are not what is sent: the field's rubric and few-shot example, difficulty, persona, guardrails and language rule are added at run time. Showing the final text makes it possible to explain and justify a technique in the demo without opening the code. The text comes from the same functions the calls use, so what is shown is what is sent (tested). Developer mode only, like everything about prompts; collapsed because each prompt is long. Each tab shows the word count and an **estimated** token count (characters ÷ 4) rather than an exact one: `tiktoken` would be a new dependency, exact only for GPT-5 (not for the Gemini judge), and the real input tokens of a run are already in the comparison table. The estimate is enough to compare sizes: zero-shot ≈ 800 tokens, combined ≈ 1,290, judge ≈ 860 (English, IT / Software). |
| 2026-10-06 | **Sample JD** as a third source in section 2: **one per field**, **read-only** (#38) | Lets a user or the demo try the app without a JD at hand. One per field so the sample matches section 1 (a fixed IT sample would trigger the field / JD mismatch for other fields), and adding a field stays data-only (`config.SAMPLE_JDS`). Read-only so it is analysed exactly as shown; to change it, a user copies it into Paste text. The samples stay in English like the prompts; the analysis replies in the selected language. They go through the same checks, guard and cost path as a pasted JD. |

## 7. Prompt experiments

Findings on which technique and settings work best, and why, are recorded in [prompt-experiments.md](prompt-experiments.md).

## 8. Setup and running

```bash
uv sync
cp .env.example .env              # then set OPENROUTER_API_KEY
uv run streamlit run app.py
uv run pytest
```

## 9. Known limitations and risks

- LLM output can be wrong or inconsistent; feedback is guidance, not a verdict.
- Prompt-injection filters are heuristic and can be bypassed; defence relies on multiple layers.
- API usage costs money; rate limits cap spend per session.
- UI translations were written with AI assistance and should be reviewed by native speakers.
- The LLM guard model is off by default (#43): rephrased or non-English injection attempts that the regex misses are only stopped by the system-prompt guardrail and the output check, unless the user switches on the extra security check.
- Settings changed in developer mode (prompt, model, reasoning effort and so on) stay in use after developer mode is switched off, until the page is refreshed; see [default-settings.md](default-settings.md) (#40).
- Urdu and Arabic text is shown left-aligned (Streamlit has no built-in right-to-left layout); words render correctly but alignment is not RTL.
- The model is instructed to answer in the selected language; this is not enforced by code, so occasional mixed-language output is possible.
- Prompt-injection detection is strongest in English; other languages have basic regex patterns only. The LLM guard model (#36) understands all six languages, but it is a model: it can be wrong both ways and can itself be targeted by the text it reads.
- The guard model adds one cheap call (gpt-5-nano, low reasoning effort, ≈ $0.0001) and about 3–4 s (median 3.4 s, up to ~7 s) to every JD analysis and interview answer. It was tested on 9 texts × 3 runs in English and German only. It **fails open**: if the guard call fails, the text is checked by the regex filter and the system-prompt guardrail only. Users aren't told; in developer mode the price line shows "guard: failed, not checked" (#37). Its cost is included in the price shown for the analysis or reply; its tokens are not in the per-reply token details (only in the session totals).
- The job-description check is looser with multilingual keywords (e.g. `poste`, `profil`, `candidat` also match inside English words); the system-prompt guardrail still refuses off-topic requests.
- Difficulty and persona are shown in the interview section, after the JD analysis, so the analysis itself always uses the values set at that time (default easy / friendly since #42; medium / neutral before); the interview questions and feedback use the chosen values.
- High reasoning effort needs `max_tokens` ≥ ~12,000; below that the answer is cut off and the user sees a "please try again" error.
- The cost calculation uses the standard input price; if OpenRouter applies a cached-input discount (`input_cache_read`), the shown cost can be slightly higher than billed. There is no price estimate before sending.
- The LLM judge (Hard #5, Gemini 3.8 Flash) agrees with the human ranking on structure but is milder (it takes 1 point off for closing chat where the human took 2, and doesn't notice missing Markdown headings), and single judgements can be inconsistent. Its scores are a repeatable signal, compared with human review rather than trusted blindly. It is outside the Sprint 1 model list (judge calls only).
- A model blocked by the account's OpenRouter guardrail shows the generic "AI service returned an error" message rather than a specific one.
- JD retrieval (Medium #6) adds one embedding call per answer and one when the interview starts (≈ $0.00001 each), so a 6-question interview makes about 14 calls instead of 7. A short JD becomes only 1–3 chunks, so retrieval often returns most of it; it pays off for longer job descriptions. If an embedding call fails, the interview continues without retrieval.
- Off-topic messages in the mock interview are refused without a score and don't count as an answer only with the JSON prompts (`combined`, the default, and `structured_json`). With the free-text prompts (Prompt lab / developer mode) the model is told to refuse too, but the app can't detect it, so the message counts as one of the 6 answers.
- The safety net that stops a candidate getting stuck on one question (#33) is only guaranteed with the JSON prompts (the default): it uses a stricter schema. With free-text prompts (developer mode) it is a prompt note only.
- Whether a message is "not an answer" is decided by the model. In the live check, an answer to a different question was also refused (sent back to the question, no score); a weak answer that only partly addresses the question could be refused too.
- The default `combined` prompt scores about one point more leniently than the single-technique prompts on the same answer (5/10 vs 4/10 in the #21 check): its few-shot example is a very weak answer scored 4/10, and the model scores relative to it.
- If an interview reply fails (e.g. a timeout), the dialog shows the error; after **Close** the typed answer is gone and has to be sent again. The Prompt lab doesn't use the blocking dialog yet, so a click during a comparison still cancels it.
- The field isn't checked against the job description: a mismatching field gives no warning. Measured: with a clear JD this barely matters (#30); with a short, vague JD the plan and questions still follow the JD, but the wrong field scored a good answer about a point lower (#32). Tracked in [field-selection.md](field-selection.md).
- A plan generated before a language switch stays in its original language until **Re-analyse** is clicked (one paid call).

## 10. Future improvements

- LangChain chains/agents (Hard #2) and vector DB for repeated-question detection (Hard #3).
- Image generation (Medium #8).
- Additional domains (Finance, HR / Communication).
- Score calibration for the `combined` prompt: a second few-shot example of a mid-quality answer scored 4/10, so the scale has two anchors.
- A better LLM judge (Hard #5 follow-up): pairwise comparison or checklist criteria instead of absolute 1–5 scores, a stronger judge model once the guardrail allows one, and judging the interview feedback too.
