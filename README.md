# Interview Preparation App

A single-page Streamlit app that helps you prepare for a specific job interview with LLMs via OpenRouter.
Paste a job description, get an analysis and a preparation plan, then practise in a chat-based mock interview that scores every answer.

Sprint 1 (prompt engineering) project of an AI engineering course. The brief is in [TaskDescription.md](TaskDescription.md).

## What it does

1. **Choose your field**: IT / Software, AI Engineering, Data Science / Analytics or Product Management.
2. **Analyse the job**: paste a job description or upload a `.txt`, `.pdf` or `.docx`. You get the role summary, seniority, key skills, focus areas, likely technical and behavioural questions, skill gaps, questions to ask the interviewer, and a step-by-step preparation strategy.
3. **Mock interview**: 6 questions, one at a time, mixing technical and behavioural (STAR) questions. Every answer gets a score out of 10, strengths, improvements and a stronger model answer, grounded in the most relevant passages of the job description (RAG). It ends with an overall summary. Choose the difficulty (easy / medium / hard) and interviewer style (friendly / neutral / strict) before you start, and download the transcript at any time.
4. **Price**: every response shows what it cost, calculated from live OpenRouter prices.
5. **Languages**: the whole UI and all AI answers in English, German, French, Spanish, Urdu or Arabic.

**Developer mode** (sidebar toggle) adds the model settings, the choice of system prompt, session usage and the **Prompt lab**. The Prompt lab compares prompts or reasoning efforts side by side, optionally scored by an LLM judge.

## Tasks completed

| Level | Tasks |
|---|---|
| Required | #1 research, #2 front-end, #3 model (`openai/gpt-5-mini`), #4 five system prompts (zero-shot, few-shot, Chain-of-Thought, role/persona, structured JSON) plus a combined one (JSON + few-shot + persona, the default), #5 security guards |
| Easy | #4 difficulty levels, #7 interviewer personas, #8 tune a model setting and compare |
| Medium | #1 settings UI, #2 two JSON output formats, #3 prompt price, #6 JD retrieval (RAG), #9 developer settings separate from the user flow |
| Hard | #1 full chatbot (mock interview), #5 LLM-as-a-judge |

Each task is a GitHub issue with acceptance criteria, linked to its commits.

## Run it

Requires Python 3.12+ and [uv](https://docs.astral.sh/uv/).

```bash
uv sync
cp .env.example .env              # then set OPENROUTER_API_KEY
uv run streamlit run app.py
uv run pytest                     # LLM calls are mocked; tests never call OpenRouter
```

## Security

Input validation, a prompt-injection filter, a topic guardrail (off-topic requests are politely refused), output checks so the system prompt and API key never leak, and per-session request and token limits. User content is wrapped in delimiters and treated as data. Details and limits: [technical documentation, section 6](docs/technical-documentation.md#6-security).

## Documentation

| Document | Contents |
|---|---|
| [Core concepts](docs/core-concepts.md) | Study guide for the demo: LLMs, roles, prompting techniques, settings, output types, security, RAG, LLM-as-a-judge, lessons learned |
| [Requirements map](docs/requirements-map.md) | Where each task is implemented, documented and proven: start here to find evidence |
| [Field selection investigation](docs/field-selection.md) | What the field setting does and what happens when it doesn't match the job description (open) |
| [Project documentation](docs/project-documentation.md) | Features, requirements tracker, decisions log, known limitations |
| [Technical documentation](docs/technical-documentation.md) | Architecture, files and functions, configuration, security, changelog |
| [Prompt experiments](docs/prompt-experiments.md) | Prompt comparison, settings experiments, LLM judge, live checks |
| [Presentation guide](docs/presentation-guide.md) | Demo script and talking points per evaluation criterion |
