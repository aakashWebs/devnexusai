# DevNexusAI FRD

Source: `specs/PRD/devnexusai-prd.md`, `DevNexusAI_End_to_End_Implementation_Blueprint.docx`.

## Functional Requirements
- **FR-1**: Validate OKF v0.3 `.md` files (`type` required; warn on missing `status`/`sources`/`stale_after` or expired `stale_after`).
- **FR-2**: Retrieve ranked knowledge items by query/domain with status, freshness, and conflict flags.
- **FR-3**: Classify tasks into `feature`, `bug_fix`, `refactoring`, `code_review`, `testing`, `documentation`, `database`, or `devops`.
- **FR-4**: Return ordered skills, agents, knowledge domains, and required approvals per route.
- **FR-5**: Write execution reports to `artifacts/reports/` without secrets.
- **FR-6**: Gate tool calls via `.agents/hooks.json` (`allow` / `ask` / `deny`) with protojson output and exit code 0.
- **FR-7**: Execute local quality gates and record pass/fail/skipped outcomes honestly.
