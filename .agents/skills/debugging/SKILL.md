---
name: debugging
description: Reproduce, diagnose, and fix defects using evidence and regression tests. Use when investigating failing tests, crashes, wrong outputs, or regressions.
---

# Debugging

## Context to Read
- Failing test output, error logs, stack traces, and all callers of the suspect function.
- `knowledge/operations/runbook.md` if operational.

## Steps
1. Reproduce the failure with a minimal command or failing test first.
2. Trace to the root cause; do not patch symptoms in callers.
3. Apply the smallest root-cause fix in the shared code.
4. Keep the regression test and re-run affected tests and quality gates.

## Check
- Failure reproduced before fix and passes after fix.
- No unrelated behavior changed.
