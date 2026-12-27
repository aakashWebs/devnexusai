---
name: testing
description: Design and run unit, integration, E2E, and regression tests with real evidence. Use when verifying features, bug fixes, API contracts, or test coverage gaps.
---

# Testing

## Context to Read
- Acceptance criteria in `specs/acceptance-criteria/` and affected `src/`/`tests/` files.
- `ai-config/quality-gates.yaml`.

## Steps
1. Match tests to real behavior: happy path, boundary cases, and error paths.
2. Use temp directories (`tmp_path`) for filesystem tests; never mutate repo state or production data.
3. Run `pytest -q` and `python scripts/quality_gates.py`.
4. Record skipped tests (e.g., missing Playwright/Hercules) with exact reason; never fake green results.

## Check
- New non-trivial logic has deterministic tests.
- All executed test commands and counts recorded in report.
