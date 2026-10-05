# Field Selection Investigation

> Tracks what the **"1. Choose your field"** setting does, and what happens when it doesn't match the job description. Update this file as experiments run and decisions are made (issue [#29](https://github.com/qamran/sprint1_project/issues/29)).
>
> **Status:** 🟨 Open: understanding documented, nothing measured or changed yet · **Last updated:** 2026-10-05

## Question log

| Date | Question | Short answer | Status |
|---|---|---|---|
| 2026-10-05 | What role does the "Choose your field" selection play? | It picks a domain profile that is put into the system prompt: the coach's framing, the topics to focus on, the rubric answers are scored on and the few-shot example. See [How the field works](#how-the-field-works). | ✅ Answered from the code |
| 2026-10-05 | What happens if the field doesn't match the job description? | Nothing stops it and there is no warning. The JD analysis probably still follows the JD; the interview questions and especially the **scores** follow the wrong field's rubric. See [Field vs job description mismatch](#field-vs-job-description-mismatch). | 🟨 Hypothesis, not measured |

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

> ⚠️ **Hypothesis, not measured yet.** Everything in this section comes from reading the code and prompts. [Option A](#options) would test it.

Example: field **IT / Software** with a **Data Scientist** JD. The model gets two conflicting signals:

| Signal | Says |
|---|---|
| The JD (user message, in `<job_description>` tags) | statistics, A/B testing, SQL, ML models |
| The field (system prompt) | "assistant for the IT / Software domain", focus on system design, APIs and debugging, rubric "correctness, technical reasoning, trade-offs", the URL-shortener example |

Expected effect:

| Part of the app | Expected result | Why |
|---|---|---|
| JD analysis | Mostly follows the JD, perhaps with a software-engineering slant (more code-quality or system-design questions than a data-science panel would ask) | The JD is concrete and long; the field is a short frame |
| Interview questions | May drift toward software topics | The field's focus is in every interview turn |
| **Interview scores** | **Judged on the wrong rubric**: a good statistics answer judged on "trade-offs considered" rather than "statistical correctness" and "business impact"; the software example anchors the scale | The rubric and example drive the scoring |
| Errors | None: no error and no warning, just less fitting coaching | No check compares the field with the JD |

## Related gap: changing the field after an analysis

✅ **Confirmed in the code.** If the field changes after an analysis, `sections/field.py` resets the interview but **keeps the plan** made for the old field. The interview then runs with the new field while the plan on the page was written for the old one. Unlike a language change, which shows "Re-analyse to get it in the selected language", there is no notice. Recorded in the [known limitations](project-documentation.md#9-known-limitations-and-risks).

## Options

| Option | How | Cost / effort | Status |
|---|---|---|---|
| **A. Measure it** (recommended first) | One live run: a Data Science JD, analysed and interviewed with **IT / Software** and with **Data Science**, on the same fixed answer; compare the plan, the questions and the scores. Record it in [prompt-experiments.md](prompt-experiments.md) | ≈ $0.01, needs the user's OK | ⬜ Not started |
| B. Detect a mismatch | Add `detected_field` to the JD analysis JSON (`JD_ANALYSIS_SCHEMA`); if it differs from the selection, show "This job looks like Data Science. Switch field?" | Small; no extra API call (part of the same analysis) | ⬜ Decide after A |
| C. Re-analyse notice on field change | Like the language notice: "This plan was made for another field. Re-analyse?" | Small, offline | ⬜ Recommended (a real gap) |
| D. Leave it and document it | Known limitation only | None | 🟨 Done for the field-change gap |

**Recommendation:** A first, to see how much a mismatch matters; then C; then B if A shows the coaching suffers.

## Next steps

1. Get the user's decision on option A (issue, live run ≈ $0.01).
2. Record the result here and in `prompt-experiments.md`; change the mismatch section from hypothesis to finding.
3. Decide on B and C based on the result.

## Change log

| Date | Change |
|---|---|
| 2026-10-05 | Created: question log, how the field works, mismatch hypothesis, field-change gap, options A–D (#29). |
