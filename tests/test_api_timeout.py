from fastapi.testclient import TestClient

from app.main import app
from app.llm_client import LLMTimeoutError
import app.main as main_module


client = TestClient(app)


def test_api_returns_504_on_llm_timeout(monkeypatch):
    def fake_validate(*args, **kwargs):
        raise LLMTimeoutError("Local LLM request timed out.")

    monkeypatch.setattr(main_module, "validate_with_llm", fake_validate)

    response = client.post(
        "/api/v1/validate",
        json={
            "department": "CSE",
            "title": "Mid-Semester Lab Schedule",
            "body": "All 2nd-year CSE students must submit lab records by Friday 5:00 PM."
        }
    )

    assert response.status_code == 504
    assert response.json()["detail"] == "Local LLM request timed out."