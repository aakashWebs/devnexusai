# Implementation Plan: TASK-RT-001

## Scope
1. Surface OKF `warnings` and `conflict_note` in `render_execution_report` (`src/devnexus/report.py`) and `plan` text output (`scripts/orchestrate.py`).
2. Record verified GitHub CLI (`gh`) status in `knowledge/integrations/tooling-status.md`.
3. Add focused unit tests in `tests/test_router.py`.

Out of scope: changing `src/devnexus/okf.py` retrieval logic, CLI flags, `--json` output shape, or adding new modules/dependencies.

## Approvals (`ai-config/permissions.yaml`)
- Required: **None** (all edits fall under `automatic`: `edit_workspace_source_tests_docs`, `run_local_tests_lint_validation`).
- Denied boundary: no tokens/PATs in docs, tests, or reports (account handle and scope names only).

## Affected Modules, Callers, and Risks
| Target File | Known Callers / Dependents | Risk & Mitigation |
| :--- | :--- | :--- |
| `src/devnexus/report.py` (`render_execution_report`) | `scripts/orchestrate.py`, `tests/test_router.py` | Caller dicts may omit `warnings`/`conflict_note` or pass `None`. Use `k.get("warnings") or []` and `k.get("conflict_note")`. Keep final `redact_secrets(body)`. |
| `scripts/orchestrate.py` (`main`, `plan` text branch) | CLI users (`knowledge/api/cli-contracts.md`) | Match `scripts/retrieve_knowledge.py` indentation/labels (`    WARN:`, `    CONFLICT:`). Leave `--json` and `classify` unchanged. |
| `knowledge/integrations/tooling-status.md` | `scripts/validate_okf.py`, `scripts/retrieve_knowledge.py` | Preserve valid OKF v0.3 frontmatter (`status: stable`, `stale_after`, `sources`, `verified`). Keep existing `verified` entry; append new `gh` verification entry (do not overwrite prior audit). |
| `tests/test_router.py` | `pytest -q` (`ai-config/quality-gates.yaml`) | Use synthetic `plan` dicts (no mutation of `knowledge/`). Avoid secret-like strings so `secret_scan` passes. |

Note: repo-wide grep not run (planner toolset has no shell/search tool); callers above verified from directly read files only.

## Ordered Task List

### Step 1 — `src/devnexus/report.py`
Update `render_execution_report` knowledge rendering (lines 60–63) to emit:
- `- \`{k['path']}\` (status={k['status']}, score={k['score']})`
- For each `w` in `k.get("warnings") or []`: `  - WARN: {w}`
- If `k.get("conflict_note")`: `  - CONFLICT: {k['conflict_note']}`
- Fallback when `plan.get("knowledge")` is empty: `- None retrieved`

### Step 2 — `scripts/orchestrate.py`
Update `plan` text branch (lines 55–58) to emit after each knowledge line:
- For each `w` in `k.get("warnings") or []`: `    WARN: {w}`
- If `k.get("conflict_note")`: `    CONFLICT: {k['conflict_note']}`

### Step 3 — `knowledge/integrations/tooling-status.md`
- Add row to table:
  `| GitHub (\`gh\`) | Verified | \`gh\` CLI authenticated (scopes: \`repo, read:org, gist, workflow\`) | PR/issue/repo ops available via \`gh\` |`
- Update frontmatter minimally: add `github` to `tags`, mention `GitHub` in `description`, append verification entry to `verified` (timestamped UTC; no secrets).
- Keep `status: stable`, `stale_after: "2027-03-27T00:00:00Z"`, and all existing rows intact.

### Step 4 — `tests/test_router.py`
Add 2 focused tests:
1. `test_report_renders_okf_warnings_and_conflicts`: passes 1 item with `warnings` + `conflict_note` and 1 item omitting both keys; asserts `  - WARN: ...` and `  - CONFLICT: ...` appear once under the flagged item and `render_execution_report` does not raise.
2. `test_orchestrate_plan_text_renders_warnings_and_conflicts`: loads `scripts/orchestrate.py` via `importlib.util.spec_from_file_location`, monkeypatches `build_plan` and `sys.argv = ["orchestrate.py", "plan", "demo task"]`, runs `main()`, asserts exit code `0` and stdout includes `    WARN: ...` and `    CONFLICT: ...` once (none for clean item).

### Step 5 — Verify
Run from repo root:
- `pytest -q tests/test_router.py`
- `python scripts/validate_okf.py`
- `python scripts/quality_gates.py`

## Binary Acceptance Checks (Pass / Fail)
1. [ ] `render_execution_report` outputs `  - WARN: <msg>` for each item in `k["warnings"]` and `  - CONFLICT: <note>` when `k.get("conflict_note")` is truthy.
2. [ ] `render_execution_report` succeeds with `- None retrieved` on empty `knowledge` and emits no warning/conflict lines when keys are omitted or empty.
3. [ ] `render_execution_report` output still passes through `redact_secrets`.
4. [ ] `scripts/orchestrate.py plan` text output prints `    WARN: <msg>` and `    CONFLICT: <note>` matching `scripts/retrieve_knowledge.py`.
5. [ ] `scripts/orchestrate.py plan --json` and `classify` behavior unchanged.
6. [ ] `knowledge/integrations/tooling-status.md` records `gh` authenticated (handle redacted) with scopes `repo, read:org, gist, workflow`, zero tokens/secrets, and existing rows preserved.
7. [ ] `python scripts/validate_okf.py` exits `0` with `0` errors.
8. [ ] `pytest -q tests/test_router.py` exits `0` with both new tests passing.
9. [ ] `python scripts/quality_gates.py` exits `0` (all required gates pass, including `secret-scan` and `unit-and-e2e-tests`).
