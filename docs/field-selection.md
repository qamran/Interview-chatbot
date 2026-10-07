# Field Selection Investigation

> Tracks what the **"1. Choose your field"** setting does, and what happens when it doesn't match the job description. Update this file as experiments run and decisions are made (issue [#29](https://github.com/TuringCollegeSubmissions/qshahz-AE.AFA.updated0209.1.6/issues/29)).
>
> **Status:** ✅ Measured with a clear JD (#30) and a vague JD (#32); field-change notice built (#31); mismatch detection dropped · **Last updated:** 2026-10-05

## Question log

| Date | Question | Short answer | Status |
|---|---|---|---|
| 2026-10-05 | What role does the "Choose your field" selection play? | It picks a domain profile that is put into the system prompt: the coach's framing, the topics to focus on, the rubric answers are scored on and the few-shot example. See [How the field works](#how-the-field-works). | ✅ Answered from the code |
| 2026-10-05 | What happens if the field doesn't match the job description? | Nothing stops it and there is no warning. **Measured:** with a clear JD, almost nothing changes. The plan, the questions and the scores follow the JD; only small traces of the wrong field remain. See [Field vs job description mismatch](#field-vs-job-description-mismatch). | ✅ Measured (#30), for a clear JD |
| 2026-10-05 | Does the field matter more when the JD is short and vague? | Only for the **scores**: the matching field gave 8/10 twice, the wrong one 7/10 twice. The plan and the questions still followed the JD, whose title ("Analyst") was enough. See [Measured with a vague JD](#measured-with-a-vague-jd). | ✅ Measured (#32) |

## How the field works

The selected field (`st.session_state.domain`, set in `sections/field.py`) picks one entry of `DOMAIN_GUIDES` in `src/prompts.py`. `build_system_prompt()` puts its parts into the system prompt, the hidden instructions sent with every analysis and interview call.

| Part | Example for IT / Software | Effect |
|---|---|---|
| **Name** | "IT / Software" | Frames the coach: "You are an interview preparation assistant for the IT / Software domain." |
| **Focus** | "programming fundamentals, system design, testing, debugging, APIs, databases, code quality and collaboration" | The topics the interviewer concentrates on |
| **Rubric** | "correctness, depth of technical reasoning, trade-offs considered, clarity, real examples" | What a good answer is judged on, so it shapes the 1–10 scores |
| **Few-shot example** | A URL-shortener question, a weak one-line answer and feedback scored 4/10 | Shows the expected depth and style of feedback, and anchors the score scale |

The four fields differ a lot:

| Field | Rubric (what answers are scored on) |
|---|---|
| IT / Software | correctness, depth of technical reasoning, trade-offs considered, clarity, real examples |
| AI Engineering | understanding of LLM behaviour, practical design choices, evaluation mindset, cost/latency awareness, safety awareness |
| Data Science / Analytics | statistical correctness, structured problem solving, business impact, clarity of communication |
| Product Management | user focus, structured thinking, clear metrics, prioritisation logic, communication |

### Which prompt uses which part

| System prompt | Name | Focus | Rubric | Example |
|---|---|---|---|---|
| **`combined`** (default) | ✅ | ✅ | ✅ | ✅ |
| `role_persona` | ✅ | ✅ | ✅ | — |
| `few_shot` | ✅ | — | — | ✅ |
| `chain_of_thought` | ✅ | — | ✅ | — |
| `structured_json` | ✅ | — | ✅ | — |
| `zero_shot` | ✅ | — | — | — |
| LLM judge (Prompt lab) | ✅ | — | — | — |

The default prompt uses the field the most. The judge only sees the field name; it scores with its own fixed rubric (`JUDGE_RUBRIC`: relevance, depth, structure), so prompts can be compared fairly.

### Where it shows in the app

- **2. Analyse the job:** the plan is written from the field's point of view.
- **4. Mock interview:** questions, feedback and scores follow the field's focus and rubric.
- Changing the field **resets a running interview** (`sections/field.py` calls `reset_interview()`).
- Shown in the interview's progress line, the downloaded transcript and the Prompt lab caption.

**Why it exists:** the JD says a lot about the role, but not *how interviewers in that profession judge answers*. A one-word choice gives the model that expert context. Adding a field only means adding an entry to `DOMAIN_GUIDES` and `config.DOMAINS`, with no new code.

## Field vs job description mismatch

> ✅ **Measured on 2026-10-05** ([live check #30](prompt-experiments.md#field--job-description-mismatch-live-check-30), 8 calls, $0.0146). The hypothesis below was **mostly wrong**; the measured result follows it.

Example: field **IT / Software** with a **Data Scientist** JD. The model gets two conflicting signals:

| Signal | Says |
|---|---|
| The JD (user message, in `<job_description>` tags) | statistics, A/B testing, SQL, ML models |
| The field (system prompt) | "assistant for the IT / Software domain", focus on system design, APIs and debugging, rubric "correctness, technical reasoning, trade-offs", the URL-shortener example |

Expected effect (the hypothesis before the run):

| Part of the app | Expected result | Why |
|---|---|---|
| JD analysis | Mostly follows the JD, perhaps with a software-engineering slant (more code-quality or system-design questions than a data-science panel would ask) | The JD is concrete and long; the field is a short frame |
| Interview questions | May drift toward software topics | The field's focus is in every interview turn |
| **Interview scores** | **Judged on the wrong rubric**: a good statistics answer judged on "trade-offs considered" rather than "statistical correctness" and "business impact"; the software example anchors the scale | The rubric and example drive the scoring |
| Errors | None: no error and no warning, just less fitting coaching | No check compares the field with the JD |

### Measured result

Data Scientist JD, field **IT / Software** vs **Data Science / Analytics**, default `combined` prompt, seed 42:

| Part of the app | Hypothesis | Measured |
|---|---|---|
| JD analysis | Mostly follows the JD, with a software slant | ✅ Follows the JD: both plans fully data science (2 software-topic terms each). Small traces only: "requirement → design → trade-offs" answer structure, query-performance tips; 15% longer |
| Interview questions | Drift toward software | ❌ No drift: both first questions were A/B-test design questions |
| Interview scores | Judged on the wrong rubric | ❌ No difference: 7/10 in all four runs, with the same criticisms (MDE, randomisation, stopping rules, multiple testing) |
| Interview flow | — | Differed once: the matching field moved on to a behavioural STAR question, the mismatch asked another technical one |

**Why:** the JD is long and concrete, while the field is a short frame, so the JD carries the role.

### Measured with a vague JD

A 317-character "Analyst, Growth team" posting with no tools, methods or responsibilities ([live check #32](prompt-experiments.md#field-check-with-a-short-vague-jd-32), 8 calls, $0.0133):

| Part of the app | Wrong field (IT / Software) | Right field (Data Science) |
|---|---|---|
| JD analysis | Product / growth analyst plan, no software slant, 638 words | The same kind of plan, 773 words |
| First question | SQL (retention cohorts) | SQL (conversion by channel) |
| **Score for the same answer** | **7, 7** | **8, 8** |

**Takeaway:** the field mostly matters for **scoring**, and only when the JD gives little to judge against; even then the job title steers the plan and the questions. **Not tested:** a JD with no role signal at all, and other field pairs.

## Related gap: changing the field after an analysis

✅ **Fixed (#31).** If the field changes after an analysis, `sections/field.py` resets the interview but keeps the plan made for the old field. The app now remembers that field (`jd_analysis_domain`) and shows "This plan was made for the field IT / Software. Re-analyse to tailor it to the selected field." with the **Re-analyse** button, like the language notice. If both the language and the field changed, one notice covers both.

## Options

| Option | How | Cost / effort | Status |
|---|---|---|---|
| **A. Measure it** | One live run: a Data Science JD, analysed and interviewed with **IT / Software** and with **Data Science**, on the same fixed answer; compare the plan, the questions and the scores. Recorded in [prompt-experiments.md](prompt-experiments.md#field--job-description-mismatch-live-check-30) | 8 calls, $0.0146 | ✅ Done (#30): little effect for a clear JD |
| B. Detect a mismatch | Add `detected_field` to the JD analysis JSON (`JD_ANALYSIS_SCHEMA`); if it differs from the selection, show "This job looks like Data Science. Switch field?" | Small; no extra API call (part of the same analysis) | ✖ Not worth it: a mismatch barely changes the coaching for a clear JD |
| C. Re-analyse notice on field change | Like the language notice: "This plan was made for another field. Re-analyse?" | Small, offline | ✅ Done (#31) |
| D. Leave it and document it | Known limitation only | None | — (the gap is fixed by C) |

**Decision:** B is not built: a mismatch barely changes the plan or the questions, and the score effect (about a point, with a thin JD) doesn't justify an automatic check. C is built (#31), so a changed field always leads to a matching plan.

## Next steps

1. ~~Run option A~~: done (#30).
2. ~~Option C~~: done (#31).
3. ~~Repeat A with a short, vague JD~~: done (#32).
4. Optional: a JD with no role signal at all, or another field pair (≈ $0.015 each).

## Change log

| Date | Change |
|---|---|
| 2026-10-05 | Created: question log, how the field works, mismatch hypothesis, field-change gap, options A–D (#29). |
| 2026-10-05 | Option A measured (#30): the hypothesis was mostly wrong; for a clear JD the field barely matters. B dropped, C optional. |
| 2026-10-05 | Vague-JD check (#32): the field affects only the score (8 vs 7). Field-change notice built (#31). |
