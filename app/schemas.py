"""Pydantic models defining the API request, LLM output, and DB response shapes."""

from datetime import datetime
from pydantic import BaseModel, Field


class CircularRequest(BaseModel):
    """Input payload submitted by a department for circular validation."""

    department: str = Field(..., min_length=2, max_length=20, examples=["CSE"])
    title: str = Field(..., min_length=3, max_length=200, examples=["Mid-Semester Lab Schedule"])
    body: str = Field(
        ...,
        min_length=10,
        max_length=5000,
        examples=["All 2nd-year CSE students must submit lab records by Friday 5:00 PM."],
    )

class LLMExtractionResult(BaseModel):
    """Raw entities extracted from a circular by the local LLM."""

    start_date: str | None = None
    end_date: str | None = None


class LLMValidationResult(BaseModel):
    """Structured JSON verdict expected from the local Ollama model."""

    is_valid: bool
    category: str = Field(..., min_length=1, max_length=50)
    summary: str = Field(..., min_length=1)
    issues: list[str] = Field(default_factory=list)


class CircularRecordResponse(BaseModel):
    """Saved database record returned by both POST and GET endpoints."""

    id: int
    department: str
    title: str
    body: str
    is_valid: bool
    category: str
    summary: str
    issues: list[str]
    created_at: datetime
