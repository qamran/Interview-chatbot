"""Central configuration: models, defaults, options and limits."""

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
OPENROUTER_MODELS_URL = f"{OPENROUTER_BASE_URL}/models"  # public prices (Medium #3)
PRICING_CACHE_SECONDS = 3600
PRICING_RETRY_SECONDS = 60
PRICING_TIMEOUT_SECONDS = 5
CHARS_PER_TOKEN = 4  # #39: OpenAI's rule of thumb for English, for prompt-size estimates only
APP_TITLE = "Interview Prep Coach"

# Sprint 1 allow-list (see TaskDescription.md, requirement #3).
DEFAULT_MODEL = "openai/gpt-5-mini"
ALLOWED_MODELS = [
    "openai/gpt-5-mini",
    "openai/gpt-5-nano",
    "openai/gpt-5",
]
EMBEDDING_MODEL = "qwen/qwen3-embedding-8b"
EMBEDDING_MODELS = [
    "qwen/qwen3-embedding-8b",
    "openai/text-embedding-3-small",
    "openai/text-embedding-3-large",
]
# Embedding models are listed (with prices) on their own endpoint.
OPENROUTER_EMBEDDING_MODELS_URL = f"{OPENROUTER_BASE_URL}/embeddings/models"

# JD retrieval (Medium #6). Chunks are a few bullet points each: small enough
# that a retrieved chunk is about one topic, big enough to keep its context.
# The overlap repeats the end of a chunk at the start of the next, so a
# requirement split across a boundary is still found whole in one of them.
RAG_CHUNK_CHARS = 500
RAG_CHUNK_OVERLAP = 100
RAG_TOP_K = 3
IMAGE_MODEL = "google/gemini-2.5-flash-image"

# Model settings. GPT-5 models are reasoning models: max_tokens includes the
# hidden reasoning tokens, so it needs headroom beyond the visible answer.
# The allowed GPT-5 models do not list temperature in their OpenRouter
# supported_parameters, so it is ignored; the control stays for teaching.
DEFAULT_TEMPERATURE: float | None = None  # None = use the model's default
DEFAULT_SEED: int | None = None  # None = no seed (normal run-to-run variation)
DEFAULT_MAX_TOKENS = 4000
DEFAULT_REASONING_EFFORT = "low"
REASONING_EFFORTS = ["minimal", "low", "medium", "high"]
REQUEST_TIMEOUT_SECONDS = 90

# LLM-as-a-judge (Hard #5). The judge is the measuring instrument, so its
# settings are fixed and independent of the settings being compared.
# A model from another provider than the judged gpt-5-mini (OpenAI) avoids
# self-preference bias. openai/gpt-5 and openai/gpt-4o are blocked by our
# OpenRouter guardrail (404 "model-ignored-by-guardrail"); gpt-4o-mini
# worked but gave every analysis 5/5. Gemini 3.8 Flash is outside the
# Sprint 1 list, so it is allowed for judge calls only: ALLOWED_MODELS (the
# list the app uses) is unchanged.
JUDGE_MODEL = "google/gemini-3.8-flash"
JUDGE_ONLY_MODELS = ["google/gemini-3.8-flash"]
# A reasoning model that also supports temperature: low effort (like the app
# default) and temperature 0 to keep the judge as consistent as possible.
JUDGE_REASONING_EFFORT: str | None = "low"
JUDGE_TEMPERATURE: float | None = 0.0
JUDGE_MAX_TOKENS = 4000
JUDGE_CRITERIA = ["relevance", "depth", "structure"]  # scored 1-5 each
JUDGE_SCORES = [1, 2, 3, 4, 5]
MAX_JUDGED_CHARS = 30000  # a high-effort analysis can exceed 14,000 characters
# Guard model (#36): a second injection / topic check after the regex filter.
# The cheapest allowed model is enough for a few yes/no questions. Low, not
# minimal, reasoning: in the live check minimal (0 reasoning tokens) was right
# 23/27 times, low 27/27, for ~$0.0001 and ~2 s more per check. Reasoning
# tokens count toward max_tokens (low used ~100), so the cap leaves room for
# them: a truncated verdict fails open.
# Default for new sessions; developers switch it per session in the sidebar (#43).
GUARD_ENABLED = False  # False skips the guard call (the regex filter still runs)
GUARD_MODEL = "openai/gpt-5-nano"
GUARD_REASONING_EFFORT: str | None = "low"
GUARD_MAX_TOKENS = 1000
LAB_MAX_RUNS = 4  # runs per option in the Prompt lab; 6 prompts x 4 runs x 2 calls + 1 guard = 49 < 60

# Languages: code -> English name (used in prompts) and native label (selector).
DEFAULT_LANGUAGE = "en"
LANGUAGES = {
    "en": "English",
    "de": "German",
    "fr": "French",
    "es": "Spanish",
    "ur": "Urdu",
    "ar": "Arabic",
}
LANGUAGE_LABELS = {
    "en": "English",
    "de": "Deutsch",
    "fr": "Français",
    "es": "Español",
    "ur": "اردو",
    "ar": "العربية",
}

DOMAINS = [
    "IT / Software",
    "AI Engineering",
    "Data Science / Analytics",
    "Product Management",
]
DEFAULT_DOMAIN = "IT / Software"

# #38: one ready-made JD per field, so the app can be tried (and demoed) without
# a JD at hand. Kept in English like the prompts; the analysis replies in the UI language.
# Interview-chatbot #46: most users have the JD as a file, so the uploader is shown first.
JD_SOURCES = ["paste", "upload", "sample"]
DEFAULT_JD_SOURCE = "upload"

SAMPLE_JDS = {
    "IT / Software": """Senior Backend Developer (Python), Platform Team

We are looking for a Senior Backend Developer to design and run the services behind our B2B logistics platform. You will join a cross-functional team of six engineers, a product manager and a designer.

Responsibilities
- Design, build and maintain REST APIs in Python (FastAPI) used by web and mobile clients
- Model data and write efficient queries in PostgreSQL; plan schema migrations
- Improve reliability: monitoring, alerting, incident follow-ups and on-call (one week in six)
- Review code, mentor two junior developers and take part in architecture decisions
- Work with product to break features into small, testable increments

Requirements
- 5+ years of professional experience in backend development, at least 3 with Python
- Strong knowledge of SQL, relational data modelling and API design
- Experience with Docker, CI/CD pipelines and a cloud provider (AWS or GCP)
- Automated testing habits (pytest or similar)
- Clear written and spoken communication in English

Nice to have
- Kubernetes, message queues (RabbitMQ or Kafka), event-driven architecture
- Experience in logistics or supply-chain software

Benefits: hybrid work (2 office days), learning budget, 30 days of holiday.""",
    "AI Engineering": """AI Engineer, LLM Applications

We are hiring an AI Engineer to build LLM-powered features for our customer-support product, used by 400 companies. You will work in a team of four engineers and one data scientist, reporting to the Head of AI.

Responsibilities
- Build and ship features on top of large language models (OpenAI, Anthropic, open-weight models)
- Design retrieval-augmented generation (RAG) pipelines: chunking, embeddings, vector search and re-ranking
- Write and version prompts; choose techniques such as few-shot, chain-of-thought and structured JSON output
- Set up evaluation: test sets, LLM-as-a-judge, regression checks before each release
- Add guardrails against prompt injection and data leakage; track latency and token cost

Requirements
- 3+ years of software engineering experience with Python
- Hands-on experience shipping at least one LLM application to production
- Knowledge of embeddings and vector databases (pgvector, Qdrant or similar)
- Understanding of model trade-offs: quality, cost, latency, context length
- Experience with APIs, Docker and cloud deployment

Nice to have
- LangChain or LlamaIndex, fine-tuning, OWASP Top 10 for LLM applications

Benefits: fully remote within Europe, conference budget, equity.""",
    "Data Science / Analytics": """Data Scientist, Growth Analytics

We are looking for a Data Scientist to help our growth team understand customer behaviour on our subscription e-commerce platform (2 million active users). You will work with product managers, marketing and data engineers.

Responsibilities
- Design, run and analyse A/B tests; advise on sample size, duration and metric choice
- Build churn and customer-lifetime-value models and explain their drivers to stakeholders
- Define and maintain core KPIs and dashboards (Looker) with the analytics engineers
- Run ad-hoc analyses in SQL and Python and turn them into clear recommendations
- Check data quality and document assumptions and limitations

Requirements
- 3+ years of experience in data science or product analytics
- Strong SQL and Python (pandas, scikit-learn); good knowledge of statistics and experiment design
- Experience presenting results to non-technical audiences
- Degree in statistics, mathematics, economics, computer science or a related field

Nice to have
- Causal inference methods (difference-in-differences, uplift modelling)
- dbt, Airflow, BigQuery or Snowflake

Benefits: hybrid work, annual bonus, learning budget.""",
    "Product Management": """Product Manager, Mobile Banking App

We are looking for a Product Manager to own the payments area of our mobile banking app (1.5 million customers). You will lead a team of five engineers and one designer and work closely with compliance, marketing and customer support.

Responsibilities
- Own the product vision, roadmap and backlog for payments and money transfers
- Run discovery: customer interviews, usability tests, data analysis and competitor research
- Write clear problem statements and user stories with acceptance criteria
- Define success metrics, set up tracking and decide based on results
- Balance customer value, business goals and regulatory requirements (PSD2, strong customer authentication)
- Communicate plans and trade-offs to stakeholders and senior management

Requirements
- 4+ years of experience as a product manager for a digital B2C product
- Proven record of shipping features that moved a measurable metric
- Experience with agile teams (Scrum or Kanban) and prioritisation frameworks (RICE, MoSCoW)
- Comfortable with analytics tools (Amplitude, SQL basics) and A/B testing
- Excellent communication and stakeholder management skills

Nice to have
- Fintech or banking experience; knowledge of payment systems

Benefits: hybrid work, company pension, 28 days of holiday.""",
}
DIFFICULTIES = ["easy", "medium", "hard"]
DEFAULT_DIFFICULTY = "easy"  # #42: start gentle; users can raise it
PERSONAS = ["friendly", "neutral", "strict"]
DEFAULT_PERSONA = "friendly"  # #42
# #41: how the candidate answers in the mock interview. "choice" = pick one of
# CHOICE_OPTION_COUNT options, each carrying a hidden 1-10 score from the model.
ANSWER_FORMATS = ["written", "choice"]
DEFAULT_ANSWER_FORMAT = "written"
CHOICE_OPTION_COUNT = 4  # CHOICE_RULE in prompts.py names one score band per option: change both together

# Security limits.
MAX_INPUT_CHARS = 4000        # a single chat answer / question
MAX_UNCOUNTED_IN_A_ROW = 2    # #33: after this many non-answers to one question, the coach must move on
MAX_JD_CHARS = 15000          # pasted or extracted job description
MIN_JD_CHARS = 100
MAX_UPLOAD_BYTES = 2 * 1024 * 1024
ALLOWED_UPLOAD_TYPES = ["txt", "pdf", "docx"]
MAX_REQUESTS_PER_SESSION = 60
MAX_TOKENS_PER_SESSION = 300_000
