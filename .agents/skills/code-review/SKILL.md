---
name: code-review
description: Perform independent, read-only review of diffs for correctness, regressions, maintainability, and scope. Use before finalizing features, bug fixes, or refactors.
---

# Code Review

## Context to Read
- `git status`, `git diff`, modified files, connected callers, and test results.

## Steps
1. Check correctness on edge cases, error paths, and callers outside the diff.
2. Flag unrelated edits, dead code, speculative abstractions, or missing tests.
3. Check for accidental secrets, weakened checks, or broken contracts.
4. Report ranked findings (`high` / `medium` / `low`) with file:line and exact fix.

## Check
- Do not modify production code during read-only review.
- State clearly what was not checked.
