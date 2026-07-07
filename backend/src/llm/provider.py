"""Single entry point for all LLM access. Provider picked by LLM_PROVIDER env var."""

import os

from langchain_core.rate_limiters import InMemoryRateLimiter

# ponytail: one shared limiter tuned to Gemini free tier (~9 req/min);
# split per-provider if we ever run gemini+groq concurrently
_rate_limiter = InMemoryRateLimiter(
    requests_per_second=0.15, check_every_n_seconds=0.5, max_bucket_size=3
)


def get_llm(spec: str | None = None):
    """Return a LangChain chat model (built-in retries) for the configured provider.

    spec: "provider" or "provider/model" (e.g. "groq", "gemini/gemini-2.5-flash");
    defaults to the LLM_PROVIDER env var and that provider's model env var.
    Uses the model's native max_retries rather than a .with_retry() wrapper so the
    result still supports bind_tools for agents.
    """
    provider, _, model = (spec or os.getenv("LLM_PROVIDER", "gemini")).partition("/")
    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(
            model=model or os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            rate_limiter=_rate_limiter,
            max_retries=5,
        )
    if provider == "groq":
        from langchain_groq import ChatGroq

        return ChatGroq(
            model=model or os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            rate_limiter=_rate_limiter,
            max_retries=5,
        )
    if provider == "claude":
        try:
            from langchain_anthropic import ChatAnthropic
        except ImportError as e:
            raise RuntimeError(
                "claude provider needs `pip install langchain-anthropic` (post-revenue)"
            ) from e
        return ChatAnthropic(
            model=model or os.getenv("CLAUDE_MODEL", "claude-sonnet-5"),
            rate_limiter=_rate_limiter,
            max_retries=5,
        )
    raise ValueError(f"Unknown LLM_PROVIDER: {provider!r} (expected gemini|groq|claude)")
