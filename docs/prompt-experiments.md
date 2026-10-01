# Prompt Experiments

> Record results from the **Prompt lab** page here (Required #4, Easy #8). This is evidence for the "Reflection and improvement" grading criteria.

## Setup

| Item | Value |
|---|---|
| Date | |
| Model | `openai/gpt-5-mini` |
| Reasoning effort / max tokens / temperature | low / 4000 / default |
| Field (domain) | |
| Job description used | (short description or link) |

## Results — JD analysis

Score each output 1–5 on the criteria below.

| Technique | Relevance | Depth | Structure | Tokens | Cost (USD) | Seconds | Notes |
|---|---|---|---|---|---|---|---|
| Zero-shot | | | | | | | |
| Few-shot | | | | | | | |
| Chain-of-Thought | | | | | | | |
| Role / persona | | | | | | | |
| Structured output (JSON) | | | | | | | |

## Results — mock interview feedback

| Technique | Feedback quality | Question quality | Consistency of score | Notes |
|---|---|---|---|---|
| Zero-shot | | | | |
| Few-shot | | | | |
| Chain-of-Thought | | | | |
| Role / persona | | | | |
| Structured output (JSON) | | | | |

## Settings experiments (Easy #8)

### Experiment 1: reasoning effort

**Question:** how does reasoning effort change the JD analysis, and what does it cost?

**Method:** one variable at a time. Same JD, prompt and model; only `reasoning_effort` changes. Each effort ran twice to show run-to-run variance. The runs used the same `analyse_jd()` path as **Prompt lab → Compare: Reasoning effort**.

| Item | Value |
|---|---|
| Date | 2026-10-01 |
| Model | `openai/gpt-5-mini` |
| Prompt | Role / persona (`role_persona`, the default) |
| Field / difficulty / persona / language | IT / Software · medium · neutral · English |
| Max tokens / temperature | 4000 (default) / not sent |
| Job description | Mid-level Backend Software Engineer (Python): FastAPI, Celery, PostgreSQL, Redis, AWS, on-call; e-commerce order platform, 2M orders/month (~1,300 characters) |
| Total spend | 9 calls, ≈ $0.055 |

**Results** (two runs per effort; prompt tokens were 754 in every run):

| Effort | Reasoning tokens | Output tokens | Cost (USD) | Seconds | Words shown | Result |
|---|---|---|---|---|---|---|
| minimal | 0 / 0 | 1,710 / 1,785 | 0.0036 / 0.0038 | 11.0 / 11.3 | 1,153 / 1,205 | ✅ Complete |
| low *(default)* | 130 / 127 | 1,802 / 1,814 | 0.0038 / 0.0038 | 12.1 / 14.4 | 1,147 / 1,194 | ✅ Complete |
| medium | 704 / 704 | 2,828 / 3,540 | 0.0058 / 0.0073 | 18.1 / 22.3 | 1,377 / 1,860 | ✅ Complete, more detail |
| high | 3,904 / ? | 4,000 / ? | 0.0082 / ? | 24.5 / 54.8 | 30 / 0 | ❌ Run 1 cut off after 30 words; run 2 returned no text (`err.no_text`) |
| high, `max_tokens` = 16000 | 6,016 | 9,147 | 0.0185 | 56.7 | 2,052 | ✅ Complete, most detail |

**Quality** (my assessment, 1–5, after reading every output):

| Effort | Relevance | Depth | Structure | Notes |
|---|---|---|---|---|
| minimal | 5 | 4 | 5 | Covers every section the prompt asks for, including a 4-week plan. Hard to tell apart from low. |
| low | 5 | 4 | 5 | Same coverage as minimal; small wording differences only. |
| medium | 5 | 4–5 | 5 | Adds sections (nice-to-have skills, practical tasks, interview-day checklist) and more distributed-systems detail (exactly-once, sagas). |
| high (16k) | 5 | 5 | 5 | For each likely question, adds **what the interviewer expects** in a strong answer, plus a 1-week and a 4-week plan. The most coaching value, at 5× the cost and time of low. |

**Findings:**

1. **Reasoning tokens are the cost driver.** Effort barely changes the prompt; it changes how many hidden tokens the model "thinks" with (0 → 130 → 704 → ~6,000). You pay for them as output tokens even though they're never shown.
2. **`max_tokens` includes the hidden reasoning tokens.** At high effort the model used 3,904 of the 4,000-token budget on reasoning, leaving almost nothing for the answer. Raising the cap to 16,000 fixed it. The settings interact: higher effort needs a higher `max_tokens`.
3. **For a structured extraction task, more reasoning doesn't improve correctness.** All complete runs were accurate and on-topic. Higher effort adds depth and extra sections, not fewer mistakes.
4. **Runs vary.** The same settings gave 1,377 vs 1,860 words at medium, and the question count varied by 50% or more between repeats. Compare settings over several runs, not one.

**Conclusion:**

- **Keep `low` as the default.** It costs about the same as minimal, keeps a little reasoning for the interview feedback and scoring (which does involve judgement), and is about 2× faster than medium.
- **medium** is a reasonable upgrade if deeper plans are worth roughly 1.5–2× the cost and time.
- **high** is only usable with `max_tokens` ≥ ~12,000. Its gain (expected-answer guidance) is better added to the prompt itself, which works at any effort level.

**Issues found** (both fixed on 2026-10-01, right after the experiment):

- A response cut off by `max_tokens` was shown as if it were complete (the 30-word high run). **Fixed:** `generate()` now checks `finish_reason == "length"` and raises `err.truncated` instead.
- A call that failed with no text was still billed, but the error was raised before the usage was recorded, so session cost and rate-limit totals under-counted it. **Fixed:** errors after a billed response carry `usage` / `cost`, and the service layer records them.

### Experiment 2: max tokens / temperature

| Setting changed | Values tried | Observed effect |
|---|---|---|
| Max tokens | 4000 vs 16000 at high effort | See experiment 1: 4000 cuts the answer off because reasoning tokens count toward the cap. |
| Temperature | — | Not tested: GPT-5 models are reasoning models and largely ignore or reject temperature (see decisions log). |

## Conclusion

- Best technique for JD analysis:
- Best technique for the interview:
- Chosen default (`DEFAULT_PROMPT` in `src/prompts.py`) and why:
