---
name: backend-development
description: Implement backend modules, services, CLI commands, validation, and error handling. Use when building features, fixing backend bugs, or refactoring server/library logic.
---

# Backend Development

## Context to Read
- Affected files in `src/` and `scripts/` plus related tests in `tests/`.
- `knowledge/api/cli-contracts.md` and `knowledge/architecture/system-overview.md`.

## Steps
1. Read callers before editing shared functions.
2. Make the smallest complete change following existing module conventions.
3. Validate inputs at trust boundaries and handle errors explicitly without hiding failures.
4. Add or update unit tests for new branches, loops, parsers, or security logic.

## Check
- `python -m compileall -q src scripts tests` exits 0.
- Targeted `pytest` passes.
