"""FastAPI entry point exposing validation and record-lookup HTTP endpoints."""

from fastapi import FastAPI, HTTPException, status

from app.database import fetch_records, insert_record
from app.llm_client import LLMResponseError, LLMTimeoutError, validate_with_llm
from app.schemas import CircularRecordResponse, CircularRequest

app = FastAPI(
    title="Departmental Request & Circular Validator",
    description="Beginner-friendly FastAPI + PostgreSQL + local Ollama starter service.",
    version="1.0.0",
)

ALLOWED_DEPARTMENTS = {"CSE", "ECE", "MECH", "CIVIL", "ADMIN", "EXAM"}


def _validate_business_rules(payload: CircularRequest) -> tuple[str, str, str]:
    """Enforce domain rules beyond Pydantic types so bad inputs fail fast with 400."""
    dept = payload.department.strip().upper()
    title = payload.title.strip()
    body = payload.body.strip()

    if dept not in ALLOWED_DEPARTMENTS:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Unsupported department '{dept}'. Allowed: {sorted(ALLOWED_DEPARTMENTS)}",
        )
    if len(title) < 3 or len(body) < 10:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Title and body cannot be blank or whitespace-only.",
        )

    return dept, title, body


@app.post(
    "/api/v1/validate",
    response_model=CircularRecordResponse,
    status_code=status.HTTP_201_CREATED,
)
def validate_circular(payload: CircularRequest) -> dict:
    """Validate a circular via local Ollama and save the structured verdict to PostgreSQL."""
    dept, title, body = _validate_business_rules(payload)
    try:
        llm_result = validate_with_llm(dept, title, body)
    except LLMTimeoutError as exc:
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail=str(exc)) from exc
    except LLMResponseError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc

    return insert_record(dept, title, body, llm_result)


@app.get("/api/v1/records", response_model=list[CircularRecordResponse])
def list_records(department: str | None = None, limit: int = 20, offset: int = 0) -> list[dict]:
    """List saved validation records with optional department filtering and pagination."""
    if limit < 1 or limit > 100 or offset < 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Query params must satisfy 1 <= limit <= 100 and offset >= 0.",
        )
    normalized_dept = department.strip() if department else None
    return fetch_records(department=normalized_dept, limit=limit, offset=offset)
