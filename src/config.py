"""Central configuration: models, defaults, options and limits."""

OPENROUTER_BASE_URL = "https://openrouter.ai/api/v1"
OPENROUTER_MODELS_URL = f"{OPENROUTER_BASE_URL}/models"  # public prices (Medium #3)
PRICING_CACHE_SECONDS = 3600
PRICING_RETRY_SECONDS = 60
PRICING_TIMEOUT_SECONDS = 5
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
GUARD_ENABLED = True  # False skips the guard call (the regex filter still runs)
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
DIFFICULTIES = ["easy", "medium", "hard"]
DEFAULT_DIFFICULTY = "medium"
PERSONAS = ["friendly", "neutral", "strict"]
DEFAULT_PERSONA = "neutral"

# Security limits.
MAX_INPUT_CHARS = 4000        # a single chat answer / question
MAX_UNCOUNTED_IN_A_ROW = 2    # #33: after this many non-answers to one question, the coach must move on
MAX_JD_CHARS = 15000          # pasted or extracted job description
MIN_JD_CHARS = 100
MAX_UPLOAD_BYTES = 2 * 1024 * 1024
ALLOWED_UPLOAD_TYPES = ["txt", "pdf", "docx"]
MAX_REQUESTS_PER_SESSION = 60
MAX_TOKENS_PER_SESSION = 300_000
