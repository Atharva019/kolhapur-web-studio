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


def test_retry_recovers_from_transient_failures(fake_gemini):
    fake = fake_gemini(fails=2)
    assert provider.get_llm().invoke("say ok").content == "ok"
    assert fake.calls == 3  # 2 failures + 1 success, within stop_after_attempt=5
