# DevNexusAI Shared Agent Instructions

Keep this file concise (<24 KB). Detailed procedures live in `.agents/skills/*/SKILL.md` and `knowledge/`.

## Core Operating Rules
- Inspect existing code, tests, and `knowledge/index.md` before editing.
- Preserve existing developer changes and untouched files (including `DevNexusAI_End_to_End_Implementation_Blueprint.docx`).
- Make the smallest complete change. Reuse existing modules (`src/devnexus/`) and installed tools before adding dependencies.
- Never claim a test, check, or integration passed unless it actually ran.
- Keep secrets, tokens, passwords, and personal data out of prompts, code, logs, and reports.

## Task Lifecycle
1. Classify task using `ai-config/task-routing.yaml` (or `python scripts/orchestrate.py classify "<request>"`).
2. Read `knowledge/index.md` and retrieve only relevant OKF docs (`python scripts/retrieve_knowledge.py "<query>"`).
3. Prefer `status: stable` docs; flag `draft`, `deprecated`, `expired`, or stale (`stale_after` passed) docs and any conflicts.
4. Activate only matching skills under `.agents/skills/`.
5. Delegate only when beneficial: start with `planner`, `developer`, `qa-engineer`, `code-reviewer`.
6. Implement scoped edits; run quality gates (`python scripts/quality_gates.py`).
7. Record execution report under `artifacts/reports/` with exact sources, tools, checks, and limitations.

## Permission Boundaries (Enforced by `.agents/hooks.json` + `src/devnexus/guard.py`)
- Automatic: read/edit inside workspace, local lint/tests, local working branch.
- Approval required (`ask`): installing dependencies, changing lockfiles, shared DB schema changes, remote git push/MR/CI changes.
- Denied (`deny`): reading secrets/credentials (`.env`, private keys), destructive commands, `DROP DATABASE`/`DROP TABLE`, push to `main`, force push, production deploys.

## Reporting
- Maintain `artifacts/reports/phase-status.md` during multi-phase work.
- List skipped checks with reason and note any risk or unverified assumption.

## Release Rules (PyPI / GitHub)
- PyPI package name is `devnexusai` (`pipx install devnexusai`); do NOT use `devnexus` (unrelated package on PyPI). CLI command is `devnexus`.
- PyPI locks every version forever: bump `version` in `pyproject.toml`, `src/devnexus/__init__.py`, and `CHANGELOG.md` before tagging `vX.Y.Z` (patch `0.1.1` bug fix, minor `0.2.0` feature, major `1.0.0` breaking).
- Publish via `.github/workflows/publish.yml` (GitHub Actions OIDC Trusted Publishing, env `pypi` / `testpypi`, no API tokens).
- Keep `DevNexusAI_End_to_End_Implementation_Blueprint.docx` private and git-ignored.
- Never push directly to `main`; push a feature branch and merge via PR on GitHub.
