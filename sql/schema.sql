-- Schema for the Departmental Request & Circular Validator service.
-- Run with: psql -U postgres -d circular_validator -f sql/schema.sql

CREATE TABLE IF NOT EXISTS circular_records (
    id SERIAL PRIMARY KEY,
    department VARCHAR(20) NOT NULL,
    title VARCHAR(200) NOT NULL,
    body TEXT NOT NULL,
    is_valid BOOLEAN NOT NULL,
    category VARCHAR(50) NOT NULL,
    summary TEXT NOT NULL,
    issues JSONB NOT NULL DEFAULT '[]'::jsonb,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT chk_department_non_empty CHECK (LENGTH(TRIM(department)) > 0),
    CONSTRAINT chk_title_non_empty CHECK (LENGTH(TRIM(title)) > 0),
    CONSTRAINT chk_body_non_empty CHECK (LENGTH(TRIM(body)) > 0)
);

-- Index chronological lookups for recent circulars.
CREATE INDEX IF NOT EXISTS idx_circular_created_at ON circular_records (created_at);
