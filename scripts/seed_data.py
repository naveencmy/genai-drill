"""Seed 10,000 synthetic circular records for PostgreSQL EXPLAIN ANALYZE benchmarks."""

from datetime import datetime, timedelta
import json
import os
import random

from dotenv import load_dotenv
import psycopg2
from psycopg2.extras import execute_values

load_dotenv()

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:postgres@localhost:5432/circular_validator",
)
TOTAL_RECORDS = 10_000
DEPARTMENTS = ["CSE", "ECE", "MECH", "CIVIL", "ADMIN", "EXAM"]
CATEGORIES = ["Notice", "Request", "Event", "Exam", "Policy"]


def build_dummy_row(index: int, now: datetime) -> tuple:
    """Create one realistic synthetic row so students can benchmark query plans."""
    dept = random.choice(DEPARTMENTS)
    category = random.choice(CATEGORIES)
    is_valid = index % 5 != 0
    issues = [] if is_valid else ["Missing deadline date or signatory."]
    created_at = now - timedelta(minutes=random.randint(1, 129_600))
    return (
        dept,
        f"{dept} {category} Circular #{index + 1}",
        f"Synthetic circular body #{index + 1} issued by {dept} for semester operations.",
        is_valid,
        category,
        f"Automated seed summary for {dept} {category.lower()} #{index + 1}.",
        json.dumps(issues),
        created_at,
    )


def seed_database(total: int = TOTAL_RECORDS) -> None:
    """Batch-insert synthetic rows in one transaction so seeding finishes in ~1 second."""
    now = datetime.utcnow()
    rows = [build_dummy_row(i, now) for i in range(total)]
    query = """
        INSERT INTO circular_records
            (department, title, body, is_valid, category, summary, issues, created_at)
        VALUES %s;
    """
    with psycopg2.connect(DATABASE_URL) as conn:
        with conn.cursor() as cur:
            execute_values(cur, query, rows, page_size=1000)
    print(f"Inserted {total} dummy records into circular_records.")


if __name__ == "__main__":
    seed_database()
