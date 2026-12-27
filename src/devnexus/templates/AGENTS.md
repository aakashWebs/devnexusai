# DevNexusAI Shared Agent Instructions

Keep this file concise (<24 KB). Detailed procedures live in `.agents/skills/*/SKILL.md` and `knowledge/`.

## Core Operating Rules
- Inspect existing code, tests, and `knowledge/index.md` before editing.
- Preserve existing developer changes and untouched files.
- Make the smallest complete change. Reuse existing modules and installed tools before adding dependencies.
- Never claim a test, check, or integration passed unless it actually ran.
- Keep secrets, tokens, passwords, and personal data out of prompts, code, logs, and reports.

## Task Lifecycle
1. Classify task using `ai-config/task-routing.yaml` (or `devnexus classify "<request>"`).
2. Read `knowledge/index.md` and retrieve only relevant OKF docs (`devnexus retrieve "<query>"`).
3. Prefer `status: stable` docs; flag `draft`, `deprecated`, `expired`, or stale (`stale_after` passed) docs and any conflicts.
4. Activate only matching skills under `.agents/skills/`.
5. Delegate only when beneficial: start with `planner`, `developer`, `qa-engineer`, `code-reviewer`.
6. Implement scoped edits; run quality gates (`devnexus gates`).
7. Record execution report under `artifacts/reports/` with exact sources, tools, checks, and limitations.

## Permission Boundaries (Enforced by `.agents/hooks.json` + `devnexus guard`)
- Automatic: read/edit inside workspace, local lint/tests, local working branch.
- Approval required (`ask`): installing dependencies, changing lockfiles, shared DB schema changes, remote git push/MR/CI changes.
- Denied (`deny`): reading secrets/credentials (`.env`, private keys), destructive commands, `DROP DATABASE`/`DROP TABLE`, push to `main`, force push, production deploys.

## Reporting
- List skipped checks with reason and note any risk or unverified assumption.
