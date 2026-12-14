# Default Settings

> Which settings the app uses when **developer mode is off**, the normal user experience, and why. Users never see or change the model settings; they only choose the options in the main flow. Issue [#40](https://github.com/TuringCollegeSubmissions/qshahz-AE.AFA.updated0209.1.6/issues/40).
>
> **Last updated:** 2026-10-06 · Values checked against the code by script on that date.

## Main calls (job description analysis and mock interview)

| Setting | Default | Where | Why |
|---|---|---|---|
| Model | `openai/gpt-5-mini` | `config.DEFAULT_MODEL` | The brief's default chat model: a good balance of quality and price |
| System prompt | `combined` (JSON + few-shot + persona) | `DEFAULT_PROMPT` in `src/prompts.py` | Best in the live checks (#21); its JSON output is what the plan and interview cards are drawn from. See [prompt-experiments.md](prompt-experiments.md) |
| Reasoning effort | `low` | `config.DEFAULT_REASONING_EFFORT` | GPT-5 models are reasoning models; low is fast and cheap, and its quality was enough in the experiments (Easy #8) |
| Temperature | not sent (the model's default) | `config.DEFAULT_TEMPERATURE = None` | The allowed GPT-5 models don't support temperature, so reasoning effort is the control instead |
| Max output tokens | 4,000 | `config.DEFAULT_MAX_TOKENS` | Upper limit per reply; hidden reasoning tokens count toward it, so it leaves headroom |
| Seed | none | `config.DEFAULT_SEED = None` | Normal run-to-run variation |
| Request timeout | 90 seconds | `config.REQUEST_TIMEOUT_SECONDS` | A slow call ends with a friendly error instead of hanging |

These are the fields of `LLMSettings` in `src/llm_client.py`; `ui.init_state()` stores one `LLMSettings()` in `st.session_state.llm_settings` at the start of a session.

## User choices in the main flow

Everyone sees and can change these; they are not developer settings.

| Setting | Default | Where | Options |
|---|---|---|---|
| Language | English | `config.DEFAULT_LANGUAGE = "en"` | English, German, French, Spanish, Urdu, Arabic (sidebar) |
| Field | IT / Software | `config.DEFAULT_DOMAIN` | IT / Software, AI Engineering, Data Science / Analytics, Product Management (section 1) |
| Job description source | Upload file (Interview-chatbot #46) | `config.DEFAULT_JD_SOURCE` | Paste text, Upload file, Sample JD (section 2) |
| Difficulty | easy (#42) | `config.DEFAULT_DIFFICULTY` | easy, medium, hard (section 4, before the interview starts) |
| Interviewer style | friendly (#42) | `config.DEFAULT_PERSONA` | friendly, neutral, strict (section 4, before the interview starts) |
| Answer format | Written | `config.DEFAULT_ANSWER_FORMAT` | Written, Multiple choice with `config.CHOICE_OPTION_COUNT` = 4 options (section 4, before the interview starts; #41) |
| Interview length | 6 questions | `INTERVIEW_LENGTH` in `src/prompts.py` | Fixed |

## Calls in the background

| Call | When | Model | Settings | Where |
|---|---|---|---|---|
| Guard check (#36) | **Off by default (#43)**; when the user switches on "Extra security check" in the sidebar: every job description analysis and interview answer, after the regex filter | `openai/gpt-5-nano` | reasoning effort `low`, max 1,000 tokens; **fails open** (if the check itself fails, the text goes through) | `config.GUARD_*` |
| JD retrieval / RAG (Medium #6) | Every interview turn | `qwen/qwen3-embedding-8b` | 500-character chunks, 100 overlapping, top 3 passages | `config.EMBEDDING_MODEL`, `config.RAG_*` |
| LLM judge (Hard #5) | Prompt lab only, so never outside developer mode | `google/gemini-3.8-flash` | temperature 0, reasoning effort `low`, max 4,000 tokens | `config.JUDGE_*` |

## Limits per session

| Limit | Value | Where |
|---|---|---|
| Requests | 60 | `config.MAX_REQUESTS_PER_SESSION` |
| Tokens | 300,000 | `config.MAX_TOKENS_PER_SESSION` |
| Job description length | 100 to 15,000 characters | `config.MIN_JD_CHARS`, `config.MAX_JD_CHARS` |
| Uploaded file | 2 MB; .txt, .pdf or .docx | `config.MAX_UPLOAD_BYTES`, `config.ALLOWED_UPLOAD_TYPES` |
| One interview answer | 4,000 characters | `config.MAX_INPUT_CHARS` |

## What users see and don't see

| Shown to users | Only in developer mode |
|---|---|
| The cost of each response ("This response cost $…"); the "Extra security check" switch (#43) | Input, output and reasoning tokens; the guard result |
| The plan and interview as cards | Model, prompt technique, reasoning effort, max tokens, temperature, seed; live model prices; session usage |
| | Retrieved JD passages per interview turn; section 5, the Prompt lab |

## Known behaviour: developer settings stay in use after switching developer mode off

The developer sidebar writes the chosen prompt and model settings to session state while it is shown (`sections/developer.py`). Switching developer mode off hides the sidebar but does **not** reset them: if a developer picks, say, `gpt-5-nano` and `zero_shot` and then turns developer mode off, the main flow keeps using `gpt-5-nano` and `zero_shot` for the rest of the session. A browser refresh starts a new session with the defaults above. Also listed under known limitations in [project-documentation.md](project-documentation.md#9-known-limitations-and-risks).
