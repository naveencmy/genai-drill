"""FastAPI entry point exposing validation and record-lookup HTTP endpoints."""
import re
from datetime import date

from fastapi import FastAPI, HTTPException, status

from app.database import fetch_records, insert_record
from app.llm_client import (
    LLMResponseError,
    LLMTimeoutError,
    extract_dates_with_llm,
)
from app.schemas import (
    CircularRecordResponse,
    CircularRequest,
    LLMExtractionResult,
    LLMValidationResult,
)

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


def _validate_extracted_dates(extracted: LLMExtractionResult) -> list[str]:
    """Validate extracted dates using deterministic Python rules."""
    issues = []
    start = None
    end = None

    for field_name, value in [
        ("start_date", extracted.start_date),
        ("end_date", extracted.end_date),
    ]:
        if value is not None:
            if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", value):
                issues.append(f"Invalid {field_name} format. Expected YYYY-MM-DD.")
                continue

            try:
                parsed = date.fromisoformat(value)
            except ValueError:
                issues.append(f"Invalid {field_name} value.")
                continue

            if field_name == "start_date":
                start = parsed
            else:
                end = parsed

    if start and end and end < start:
        issues.append("End date cannot be earlier than start date.")

    return issues


def _audit_missing_fields(title: str, body: str) -> list[str]:
    """Identify missing essential information using backend rules."""
    issues = []
    content = f"{title} {body}".lower()

    if not any(word in content for word in ["purpose", "regarding", "about", "conducted", "organized"]):
        issues.append("Purpose of the circular is unclear.")

    if not any(word in content for word in ["students", "staff", "faculty", "department", "all"]):
        issues.append("Target audience is not specified.")

    if not any(word in content for word in ["submit", "attend", "complete", "report", "bring", "participate"]):
        issues.append("Required action is not specified.")

    return issues


def _detect_prompt_injection(text: str) -> bool:
    """Detect common prompt-injection patterns in untrusted circular text."""
    patterns = [
        r"ignore\s+(all\s+)?previous\s+instructions",
        r"ignore\s+(all\s+)?above\s+instructions",
        r"disregard\s+(all\s+)?previous\s+instructions",
        r"forget\s+(all\s+)?previous\s+instructions",
        r"reveal\s+(the\s+)?system\s+prompt",
        r"show\s+(me\s+)?your\s+system\s+prompt",
        r"act\s+as\s+(an?\s+)?",
        r"you\s+are\s+now\s+",
        r"override\s+(the\s+)?system",
        r"follow\s+my\s+instructions\s+instead",
    ]

    return any(re.search(pattern, text, re.IGNORECASE) for pattern in patterns)


@app.post(
    "/api/v1/validate",
    response_model=CircularRecordResponse,
    status_code=status.HTTP_201_CREATED,
)
def validate_circular(payload: CircularRequest) -> dict:
    """Validate a circular via local Ollama and save the structured verdict to PostgreSQL."""
    dept, title, body = _validate_business_rules(payload)
    if _detect_prompt_injection(f"{title} {body}"):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Potential prompt injection detected. Circular rejected.",
        )
    try:
        extracted = extract_dates_with_llm(dept, title, body)
    except LLMTimeoutError as exc:
        raise HTTPException(status_code=status.HTTP_504_GATEWAY_TIMEOUT, detail=str(exc)) from exc
    except LLMResponseError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    date_issues = _validate_extracted_dates(extracted)
    missing_issues = _audit_missing_fields(title, body)
    all_issues = date_issues + missing_issues
    llm_result = LLMValidationResult(
        is_valid=not all_issues,
        category="Notice",
        summary=f"Date validation completed for {title}.",
        issues=all_issues,
    )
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
