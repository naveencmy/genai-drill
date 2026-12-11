# Contributing Guide

Thank you for contributing to the **Departmental Request & Circular Validator**! This repository is designed for practicing clean GitHub workflows, transparent SQL, raw HTTP status handling, and reliable local LLM integration.

## 1. Branching Workflow

Always branch from an up-to-date `main` branch and keep each pull request focused on a single issue:

```bash
git checkout main
git pull origin main
git checkout -b fix/short-issue-description
```

Recommended branch prefixes:
- `feat/` — new validation rule, endpoint capability, or test coverage
- `fix/` — bug fix in HTTP handling, database lifecycle, or LLM parsing
- `perf/` — PostgreSQL indexing or query-plan improvements
- `docs/` — README, diagrams, or code comment improvements

## 2. Commit Messages

Use [Conventional Commits](https://www.conventionalcommits.org/):

- `feat: reject circulars missing an explicit deadline`
- `fix: return 504 when local ollama request times out`
- `perf: add composite index for department record lookup`
- `docs: clarify curl examples in README`

## 3. Code Style Rules

- Keep functions **concise and under 30 lines** with shallow nesting.
- Include a plain-English docstring on every function explaining **why** it exists.
- Keep dependencies minimal—avoid wrapping raw `httpx` or `psycopg2` calls in heavy abstractions.
- Never commit `.env` files, credentials, or local database dumps.

## 4. Before Opening a Pull Request

1. Verify Python syntax and imports:
   ```bash
   python -m compileall app scripts
   ```
2. Test your change against a running PostgreSQL instance and local Ollama server (`uvicorn app.main:app --reload`).
3. Collect before/after evidence (e.g., `curl -i` output, `EXPLAIN ANALYZE` query plans, or `pg_stat_activity` counts) and paste it into the pull request template.
