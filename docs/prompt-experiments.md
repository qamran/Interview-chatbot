# Prompt Experiments

> Record results from the **Prompt lab** page here (Required #4, Easy #8). This is evidence for the "Reflection and improvement" grading criteria.

## Setup

| Item | Value |
|---|---|
| Date | 2026-10-01 |
| Model | `openai/gpt-5-mini` |
| Reasoning effort / max tokens / temperature | low / 4000 / not sent (the app defaults) |
| Field / difficulty / persona / language | IT / Software · medium · neutral · English |
| Job description used | Mid-level Backend Software Engineer (Python): FastAPI, Celery, PostgreSQL, Redis, AWS, on-call; e-commerce order platform, 2M orders/month (the same JD as the settings experiment below) |
| Runs | 15 calls, $0.038 in total: 1 JD analysis per prompt + 2 feedback runs per prompt |

**Making it a fair test.** Only the system prompt changes between runs. For the interview, every prompt evaluates **the same question and the same answer**. The first interviewer question is injected (as JSON for the JSON prompt), and one fixed JD analysis is used as context. Without this, each prompt would ask its own first question and the feedback couldn't be compared.

- **Question (behavioural):** "Tell me about a time a background job or service you owned failed in production. What happened, and what did you do?"
- **Answer (deliberately mid-quality):** "Last year our Celery workers started failing after a deploy and orders were not processed for a while. I looked at the logs, found the bug and rolled back. Then we fixed the code and redeployed, and after that it worked fine." It has the right instincts but is vague: no impact, no numbers, no prevention, and a weak STAR structure. A fair score is about 4/10.

## Results — JD analysis

Scores are my assessment (1–5) after reading every output.

| Technique | Relevance | Depth | Structure | Tokens | Cost (USD) | Seconds | Notes |
|---|---|---|---|---|---|---|---|
| Zero-shot | 5 | 4 | 3 | 2,430 | 0.0037 | 16.7 | Covers all 9 requested parts and a 4-week plan. Plain-text section titles, no Markdown headings. Ends with chatty offers ("If you want, I can…"). |
| Few-shot | 5 | 5 | 3 | 2,937 | 0.0045 | 15.3 | The most extras: a cheat-sheet of short answers, example STAR stories, presentation tips. Same plain-text formatting and closing offer. |
| Chain-of-Thought | 5 | 4 | 3 | 2,877 | 0.0043 | 14.7 | Opens with "How I evaluated this JD" (4 bullets); separates explicit from inferred skills. Plain-text formatting, closing offer. |
| Role / persona | 5 | 4 | 3 | 2,749 | 0.0042 | 13.8 | Practical and interviewer-minded (cheat-sheet, "how to present yourself"). Ends with "ask 'Start the interview.'", which doesn't match the app's Start button. |
| Structured output (JSON) | 5 | 4 | 5 | 2,516 | 0.0033 | 12.5 | Every section always present with real headings (rendered by the app, not the model). No chatty extras. Cheapest and fastest. Shortest (942 words), with no cheat-sheet or STAR story examples. |

## Results — mock interview feedback

Same question and answer for every prompt, 2 runs each.

| Technique | Feedback quality | Question quality | Consistency of score | Notes |
|---|---|---|---|---|
| Zero-shot | 4 | 4 | 4 / 5 | Correct critique, shortest feedback. A STAR-structured model answer. The only prompt whose score changed between runs. |
| Few-shot | 5 | 5 | 4 / 4 | Copies the example's style (score, strengths, specific improvements). Its model answer uses **placeholders ("about X orders", "X%")** instead of invented numbers, so the candidate fills in real figures. Asked the deepest next question (system design using the JD's 2M orders/month). |
| Chain-of-Thought | 4 | 5 | 4 / 4 | Shows "How I evaluated your answer" (STAR, depth, prevention, ownership): transparent, but the improvements come as one dense paragraph. The longest and most expensive feedback. |
| Role / persona | 5 | 5 | 4 / 4 | Frames improvements as "what interviewers look for"; the most detailed next question (bulleted sub-points). Its model answer invents specific numbers (100k tasks, 9 months). |
| Structured output (JSON) | 4 | 5 | 4 / 4 | Clean, always-the-same layout; the score is a real number field the app can read (`feedback.score`), and `finished` is a field rather than a guess. Model answer also invents numbers. |

## Prompt findings (Required #4)

1. **Every technique got the content right.** All 5 analyses covered the requested parts, and all 5 prompts scored the answer 4/10 with the same main criticisms: no impact, no root cause, no prevention, weak STAR structure. On a capable model, the technique changes **form, style and reliability** more than correctness.
2. **Structured output is the only one with reliable formatting.** "Respond in clear Markdown" didn't produce a single Markdown heading in the 4 free-text prompts: section titles came out as plain lines. With JSON, the model returns data and the app renders the headings itself, so the layout is identical every time. That control is the main argument for structured output.
3. **Free-text prompts add unrequested chat.** All 4 ended the analysis with offers like "If you want, I can…" or "ask 'Start the interview.'", which make no sense in this UI (there's a Start button). The JSON schema has nowhere to put them.
4. **Few-shot shapes style the most.** Its feedback follows the example's pattern most closely, and it was the only prompt whose model answers used placeholders instead of made-up numbers. One example was enough to steer this.
5. **Chain-of-Thought adds transparency, not accuracy.** The "How I evaluated" section explains the score, but the score was the same as the others and the output costs more.
6. **Scores are consistent** (9 of 10 runs gave 4/10). Free-text scores have to be pulled out of the text with a regex, while JSON returns the score as a field.

## Conclusion

- **Best technique for JD analysis:** **Structured output (JSON)**. It covers everything as well as the others, is the only one with consistent headings and no off-script chat, and it's the cheapest and fastest. Few-shot gives the richest content (cheat-sheet, STAR stories), but with unreliable formatting.
- **Best technique for the interview:** **Few-shot** and **Role / persona** give the best coaching text; **Structured output** is the most reliable for the app (score and `finished` are fields).
- **Chosen default (`DEFAULT_PROMPT` in `src/prompts.py`) and why:** **`structured_json`** (switched from `role_persona` on 2026-10-01), because the app shows its output to users and needs consistent formatting and reliable fields more than the extra coaching text. A possible next step is to combine techniques: add the few-shot example and the persona to the JSON prompt, so it gets the coaching style without losing reliability.
- **Limits of this experiment:** one JD, one domain, one answer, 1–2 runs per prompt; quality scores are one reviewer's judgement. LLM-as-a-judge (Hard #5) could score many runs automatically.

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
| Temperature | — | Not tested: OpenRouter's `supported_parameters` for the allowed GPT-5 models don't include `temperature`, so it is ignored (see decisions log). |
| Seed | — | Added afterwards (an optional sidebar setting) to make repeated runs comparable; set it before future comparisons. |
