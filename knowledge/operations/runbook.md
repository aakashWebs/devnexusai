---
id: operations-runbook
type: Runbook
title: DevNexusAI Operations Runbook
description: Commands to validate knowledge, route tasks, run quality gates, and handle blocked integrations.
domain: operations
tags: [runbook, operations, quality-gates, troubleshooting]
status: stable
stale_after: "2027-06-27T00:00:00Z"
sources:
  - id: api-cli
    resource: knowledge/api/cli-contracts.md
    title: DevNexusAI CLI Contracts
generated:
  by: devnexusai-bootstrap/1.0
  at: "2026-12-27T18:15:00Z"
verified:
  - by: automated:phase2-seed
    at: "2026-12-27T18:15:00Z"
related: [api-cli-contracts, integrations-tooling-status]
---

# Operations Runbook

## Routine Verification
```powershell
python scripts/validate_okf.py
python scripts/validate_config.py
python scripts/quality_gates.py
```

## Task Intake
```powershell
python scripts/orchestrate.py plan "<request>" --task-id TASK-001 --write-report
```

## Troubleshooting
- **Hook unexpectedly allows blocked command**: Run `pytest tests/test_guard.py` and verify `.agents/hooks.json` points to `../scripts/permission_guard.py` (hook cwd is `.agents/`).
- **Stale knowledge warning**: Review `sources`, re-verify content, update `verified.at` and `stale_after`.
- **Missing external CLI (`glab`, `playwright`, `hercules`)**: Request approval before installing; record skip reason in report.
