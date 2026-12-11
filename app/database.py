"""Raw PostgreSQL helpers using psycopg2 so every SQL query stays transparent."""

import json
import os
from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import RealDictCursor

from app.schemas import LLMValidationResult

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/circular_validator",
)


def get_connection():
    """Open a fresh PostgreSQL connection so each request stays isolated."""
    return psycopg2.connect(DATABASE_URL, cursor_factory=RealDictCursor)


def insert_record(
    department: str,
    title: str,
    body: str,
    result: LLMValidationResult,
) -> dict:
    """Persist a validated circular and return the inserted row with its new ID."""
    query = """
        INSERT INTO circular_records (department, title, body, is_valid, category, summary, issues)
        VALUES (%s, %s, %s, %s, %s, %s, %s::jsonb)
        RETURNING id, department, title, body, is_valid, category, summary, issues, created_at;
    """
    params = (
        department,
        title,
        body,
        result.is_valid,
        result.category,
        result.summary,
        json.dumps(result.issues),
    )
    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return dict(cur.fetchone())


def fetch_records(department: str | None = None, limit: int = 20, offset: int = 0) -> list[dict]:
    """Read newest-first records so callers can inspect or paginate past validations."""
    where_clause = "WHERE department = %s" if department else ""
    query = f"""
        SELECT id, department, title, body, is_valid, category, summary, issues, created_at
        FROM circular_records
        {where_clause}
        ORDER BY created_at DESC
        LIMIT %s OFFSET %s;
    """
    params = (department, limit, offset) if department else (limit, offset)

    with get_connection() as conn:
        with conn.cursor() as cur:
            cur.execute(query, params)
            return [dict(row) for row in cur.fetchall()]
