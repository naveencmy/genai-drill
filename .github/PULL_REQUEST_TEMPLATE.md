## Summary

<!-- Briefly describe what this PR changes and why. Keep one logical fix or feature per PR. -->

Closes #

## Type of Change

- [ ] Bug fix (HTTP status, connection lifecycle, normalization)
- [ ] Performance improvement (PostgreSQL indexing / query plan)
- [ ] Validation or LLM reliability improvement
- [ ] Documentation / diagram update

## Before & After Evidence

<!-- Paste real command output proving the fix (e.g., EXPLAIN ANALYZE plan, curl -i response, or pg_stat_activity count). -->

**Before:**
```text
Paste observed behavior before your change
```

**After:**
```text
Paste observed behavior after your change
```

## Risk Assessment

- **Affected endpoints/files:**
- **Rollback plan:** Revert this PR commit (`git revert <sha>`) or drop/recreate modified SQL index.

## Review Checklist

- [ ] Every modified or added function is under 30 lines with a plain-English docstring explaining *why*
- [ ] No new heavy frameworks or LLM wrapper libraries were added
- [ ] Tested locally against PostgreSQL and Ollama (or documented mocked checks clearly)
- [ ] Verified no `.env` or secret credentials are staged
