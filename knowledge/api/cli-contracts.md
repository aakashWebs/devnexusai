---
id: api-cli-contracts
type: Contract
title: DevNexusAI CLI Contracts
description: Input/output contracts for all scripts under scripts/.
domain: api
tags: [api, cli, scripts, contracts]
status: stable
stale_after: "2027-06-27T00:00:00Z"
sources:
  - id: frd
    resource: specs/FRD/devnexusai-frd.md
    title: DevNexusAI FRD
generated:
  by: devnexusai-bootstrap/1.0
  at: "2026-12-27T18:15:00Z"
verified:
  - by: automated:phase2-seed
    at: "2026-12-27T18:15:00Z"
related: [architecture-system-overview, operations-runbook]
---

# DevNexusAI CLI Contracts

All scripts run from repo root with Python 3.11+ and exit 0 on success, non-zero on failure (except `permission_guard.py`, which always exits 0 per Antigravity `PreToolUse` spec).

- `scripts/validate_okf.py [--root knowledge] [--strict] [--json]` — validates OKF v0.3 files (`--strict` fails on warnings).
- `scripts/retrieve_knowledge.py "<query>" [--domain D] [--limit N] [--json]` — retrieves ranked concept docs with status/freshness warnings.
- `scripts/orchestrate.py {classify|plan} "<task>" [--task-id ID] [--write-report] [--json]` — classifies task, retrieves context, prints routing plan, optionally writes `artifacts/reports/<task-id>.md`.
- `scripts/permission_guard.py` — reads Antigravity `PreToolUse` camelCase JSON on stdin; writes `{"decision": "allow|ask|deny", "reason": "..."}` on stdout.
- `scripts/quality_gates.py [--json]` — runs `ai-config/quality-gates.yaml` gates and writes `artifacts/test-results/quality-gates-latest.json`.
- `scripts/validate_config.py` — validates YAML configs, `.agents/hooks.json`, skill frontmatter, and agent frontmatter.
