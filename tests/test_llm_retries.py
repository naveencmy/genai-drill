import json
import pytest

from app.llm_client import (
    validate_with_llm,
    LLMResponseError,
)


def test_valid_json_response(monkeypatch):
    def fake_call(prompt):
        return json.dumps({
            "is_valid": True,
            "category": "Notice",
            "summary": "Lab schedule announced.",
            "issues": []
        })

    monkeypatch.setattr(
        "app.llm_client._call_ollama",
        fake_call
    )

    result = validate_with_llm(
        "CSE",
        "Lab Schedule",
        "All students must attend the lab."
    )

    assert result.is_valid is True
    assert result.category == "Notice"
    assert result.issues == []


def test_retry_with_error_feedback(monkeypatch):
    responses = iter([
        "Invalid JSON",
        json.dumps({
            "is_valid": True,
            "category": "Notice",
            "summary": "Lab schedule announced.",
            "issues": []
        })
    ])

    prompts = []

    def fake_call(prompt):
        prompts.append(prompt)
        return next(responses)

    monkeypatch.setattr(
        "app.llm_client._call_ollama",
        fake_call
    )

    result = validate_with_llm(
        "CSE",
        "Lab Schedule",
        "All students must attend the lab."
    )

    assert result.is_valid is True
    assert len(prompts) == 2
    assert "Validation error:" in prompts[1]


def test_maximum_retries_exceeded(monkeypatch):
    attempts = []

    def fake_call(prompt):
        attempts.append(prompt)
        return "Invalid JSON"

    monkeypatch.setattr(
        "app.llm_client._call_ollama",
        fake_call
    )

    with pytest.raises(LLMResponseError):
        validate_with_llm(
            "CSE",
            "Lab Schedule",
            "All students must attend the lab."
        )

    assert len(attempts) == 3