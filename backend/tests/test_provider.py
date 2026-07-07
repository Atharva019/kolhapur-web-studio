import pytest
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import AIMessage
from langchain_core.outputs import ChatGeneration, ChatResult

from src.llm import provider


class FlakyChat(BaseChatModel):
    """Fails the first `fails` calls, then answers 'ok'."""

    fails: int = 0
    calls: int = 0

    @property
    def _llm_type(self) -> str:
        return "flaky"

    def _generate(self, messages, stop=None, run_manager=None, **kwargs):
        self.calls += 1
        if self.calls <= self.fails:
            raise RuntimeError("429 rate limited")
        return ChatResult(generations=[ChatGeneration(message=AIMessage(content="ok"))])


@pytest.fixture
def fake_gemini(monkeypatch):
    def install(fails=0):
        import langchain_google_genai

        fake = FlakyChat(fails=fails)
        monkeypatch.setattr(langchain_google_genai, "ChatGoogleGenerativeAI", lambda **kw: fake)
        monkeypatch.setenv("LLM_PROVIDER", "gemini")
        return fake

    return install


def test_unknown_provider_rejected(monkeypatch):
    monkeypatch.setenv("LLM_PROVIDER", "openai")
    with pytest.raises(ValueError, match="openai"):
        provider.get_llm()


def test_gemini_invoke(fake_gemini):
    fake_gemini()
    assert provider.get_llm().invoke("say ok").content == "ok"


def test_retries_configured_on_model(monkeypatch):
    # retry moved from a .with_retry wrapper (breaks bind_tools) to the SDK's max_retries
    captured = {}

    def fake_ctor(**kw):
        captured.update(kw)
        return FlakyChat()

    import langchain_google_genai

    monkeypatch.setattr(langchain_google_genai, "ChatGoogleGenerativeAI", fake_ctor)
    monkeypatch.setenv("LLM_PROVIDER", "gemini")
    provider.get_llm()
    assert captured["max_retries"] == 5


def test_model_supports_bind_tools(fake_gemini):
    # agents need bind_tools on whatever get_llm returns
    assert hasattr(provider.get_llm(), "bind_tools")


def test_spec_overrides_provider_and_model(monkeypatch):
    captured = {}

    def fake_ctor(**kw):
        captured.update(kw)
        return FlakyChat()

    import langchain_google_genai

    monkeypatch.setattr(langchain_google_genai, "ChatGoogleGenerativeAI", fake_ctor)
    monkeypatch.setenv("LLM_PROVIDER", "groq")  # spec must win over env
    provider.get_llm("gemini/gemini-2.5-flash")
    assert captured["model"] == "gemini-2.5-flash"
