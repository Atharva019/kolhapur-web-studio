"""Single entry point for all LLM access. Provider picked by LLM_PROVIDER env var."""

import os

from langchain_core.rate_limiters import InMemoryRateLimiter

# ponytail: one shared limiter tuned to Gemini free tier (~9 req/min);
# split per-provider if we ever run gemini+groq concurrently
_rate_limiter = InMemoryRateLimiter(
    requests_per_second=0.15, check_every_n_seconds=0.5, max_bucket_size=3
)


def get_llm():
    """Return a retry-wrapped LangChain chat model for the configured provider."""
    provider = os.getenv("LLM_PROVIDER", "gemini")
    if provider == "gemini":
        from langchain_google_genai import ChatGoogleGenerativeAI

        llm = ChatGoogleGenerativeAI(
            model=os.getenv("GEMINI_MODEL", "gemini-2.5-flash"),
            rate_limiter=_rate_limiter,
        )
    elif provider == "groq":
        from langchain_groq import ChatGroq

        llm = ChatGroq(
            model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
            rate_limiter=_rate_limiter,
        )
    elif provider == "claude":
        try:
            from langchain_anthropic import ChatAnthropic
        except ImportError as e:
            raise RuntimeError(
                "claude provider needs `pip install langchain-anthropic` (post-revenue)"
            ) from e
        llm = ChatAnthropic(
            model=os.getenv("CLAUDE_MODEL", "claude-sonnet-5"),
            rate_limiter=_rate_limiter,
        )
    else:
        raise ValueError(f"Unknown LLM_PROVIDER: {provider!r} (expected gemini|groq|claude)")
    return llm.with_retry(stop_after_attempt=5, wait_exponential_jitter=True)
