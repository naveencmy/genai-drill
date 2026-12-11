# Security Policy

## Supported Versions

This starter repository is maintained on the `main` branch for active coursework and local development.

## Secret & Data Hygiene

- **Never commit `.env` files** or real database credentials (`DATABASE_URL`). Use `.env.example` as a template only.
- **Local LLM boundary**: This service sends circular payloads only to the configured local `OLLAMA_URL`. Do not point `OLLAMA_URL` to untrusted external endpoints when testing sensitive institutional text.
- **SQL safety**: Always use parameterized `%s` placeholders in `psycopg2` queries—never interpolate user strings directly into SQL.

## Reporting a Vulnerability

If you discover a security issue (such as SQL injection, credential leakage, or prompt-injection bypass):

1. **Do not** open a public issue with exploit details if the issue affects a live deployment.
2. Report it privately to the repository maintainer or via GitHub Private Vulnerability Reporting on the **Security** tab.
3. Include minimal reproduction steps and the affected file path.
