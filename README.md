# Departmental Request & Circular Validator

A minimal, beginner-friendly **FastAPI + PostgreSQL + Local Ollama** starter repository designed for 2nd-year Computer Science students. Use it to practice:

- **GitHub workflows** (branching, small PRs, issue-driven fixes)
- **Raw HTTP & schema validation** (`201`, `400`, `422`, `504` status codes without magic wrappers)
- **Local LLM reliability** (raw `httpx` calls to Ollama `/api/generate` with `temperature: 0` and a 2-retry JSON parser)
- **PostgreSQL indexing & query plans** (benchmarking `EXPLAIN ANALYZE` across 10,000 seeded rows)

---

## Architecture

![Departmental Circular Validator Architecture](docs/architecture.svg)

*Interactive diagrams: [Architecture Diagram (HTML)](docs/architecture.html) · [Request Sequence Diagram (HTML)](docs/sequence.html)*

<details>
<summary>ASCII Architecture Diagram</summary>

```text
+-------------------+        POST /api/v1/validate         +---------------------------+
|   Client / curl   | -----------------------------------> |  FastAPI (app/main.py)    |
|   or Swagger UI   | <----------------------------------- |  - Pydantic check -> 422  |
+-------------------+        201 Created / 400 / 504       |  - Business rules -> 400  |
        |                                                  +-------------+-------------+
        | GET /api/v1/records                                            |
        v                                                                v
+---------------------------+                              +---------------------------+
|  PostgreSQL (database.py) | <------- INSERT row -------- |  Ollama Client            |
|  - circular_records table |                              |  (app/llm_client.py)      |
|  - created_at index       |                              |  - POST /api/generate     |
+---------------------------+                              |  - temperature: 0         |
                                                           |  - 2 JSON parse retries   |
                                                           |  - Timeout -> 504         |
                                                           +-------------+-------------+
                                                                         |
                                                                         v
                                                           +---------------------------+
                                                           | Local Ollama (qwen2.5:3b) |
                                                           +---------------------------+
```

</details>

---

## Repository Layout

| File | Purpose |
|---|---|
| `app/main.py` | Defines `POST /api/v1/validate` and `GET /api/v1/records` plus HTTP status mapping |
| `app/schemas.py` | Pydantic models (`CircularRequest`, `LLMValidationResult`, `CircularRecordResponse`) |
| `app/llm_client.py` | Raw `httpx` POST to Ollama `/api/generate` with `temperature: 0` and 2 JSON retries |
| `app/database.py` | Plain `psycopg2` connection, `INSERT ... RETURNING`, and paginated `SELECT` queries |
| `sql/schema.sql` | `CREATE TABLE` DDL with constraints and table indexes |
| `scripts/seed_data.py` | Batch-inserts 10,000 synthetic rows for `EXPLAIN ANALYZE` speed tests |
| `.env.example` | Template for `DATABASE_URL`, `OLLAMA_URL`, and `MODEL_NAME` |
| `requirements.txt` | Minimal runtime dependencies |

---

## Local Setup

### 1. Prerequisites
- Python **3.11+**
- PostgreSQL **14+** running locally
- [Ollama](https://ollama.com/) installed locally

### 2. Pull the local model
```bash
ollama pull qwen2.5:3b
ollama serve
```

### 3. Create the Python environment
```bash
python -m venv .venv
# Windows (PowerShell): .\.venv\Scripts\Activate.ps1
# macOS/Linux:          source .venv/bin/activate
pip install -r requirements.txt
```

### 4. Configure environment variables and database
```bash
cp .env.example .env
# Windows CMD:
copy .env.example .env
# Edit .env if your PostgreSQL username/password differs

createdb circular_validator
psql -U postgres -d circular_validator -f sql/schema.sql
```

### 5. Start the API server
```bash
uvicorn app.main:app --reload
```
Open interactive docs at `http://localhost:8000/docs`.

---

## API Usage Examples

### Validate and save a circular (`POST /api/v1/validate`)
```bash
curl -X POST http://localhost:8000/api/v1/validate \
  -H "Content-Type: application/json" \
  -d '{
    "department": "CSE",
    "title": "Mid-Semester Lab Submission",
    "body": "All 2nd-year CSE students must submit lab notebooks to Room 204 by Friday 5 PM."
  }'
```

**Expected status codes:**
- `201 Created`: Validated by Ollama and saved to PostgreSQL.
- `400 Bad Request`: Failed domain/business rules (e.g., unsupported department or blank text).
- `422 Unprocessable Entity`: Malformed JSON, missing fields, or unparseable model output after retries.
- `504 Gateway Timeout`: Local Ollama took longer than 30 seconds to respond.

### Fetch stored records (`GET /api/v1/records`)
```bash
curl "http://localhost:8000/api/v1/records?department=CSE&limit=10&offset=0"
```

---

## Database Seeding & Benchmarking (10,000 Rows)

1. Seed 10,000 dummy records:
   ```bash
   python scripts/seed_data.py
   ```
2. Inspect query performance in `psql`:
   ```sql
   EXPLAIN ANALYZE
   SELECT id, department, title, is_valid, created_at
   FROM circular_records
   WHERE department = 'CSE'
   ORDER BY created_at DESC
   LIMIT 20;
   ```
3. Verify your end-to-end API behavior (`POST /api/v1/validate`, `GET /api/v1/records`), error codes, and database session usage under real PostgreSQL and Ollama runs.
