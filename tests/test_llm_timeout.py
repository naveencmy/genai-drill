import httpx
import pytest

from app.llm_client import (
    LLMTimeoutError,
    _call_ollama,
)


def test_ollama_timeout(monkeypatch):
    def fake_post(*args, **kwargs):
        raise httpx.TimeoutException("Simulated timeout")

    monkeypatch.setattr(httpx, "post", fake_post)

    with pytest.raises(LLMTimeoutError):
        _call_ollama("Test prompt")