---
id: architecture-system-overview
type: Architecture
title: DevNexusAI System Architecture
description: Component boundaries, data flow, and execution sequence for DevNexusAI.
domain: architecture
tags: [architecture, router, hooks, okf, agents]
status: stable
stale_after: "2027-06-27T00:00:00Z"
sources:
  - id: frd
    resource: specs/FRD/devnexusai-frd.md
    title: DevNexusAI FRD
  - id: assessment
    resource: artifacts/assessment/repository-assessment.md
    title: Repository Assessment
generated:
  by: devnexusai-bootstrap/1.0
  at: "2026-12-27T18:15:00Z"
verified:
  - by: automated:phase2-seed
    at: "2026-12-27T18:15:00Z"
related: [api-cli-contracts, adr-001-native-first, adr-002-okf-v03]
---

# DevNexusAI System Architecture

Flow: Developer request → `router.classify_task()` → `okf.retrieve_knowledge()` → matching skills & core agents → scoped edits in workspace guarded by `.agents/hooks.json` (`guard.evaluate_tool_call()`) → `gates.run_gates()` → `report.write_execution_report()`.

## Module Boundaries (`src/devnexus/`)
- `okf.py`: parse/validate OKF v0.3 YAML frontmatter, check freshness/status, rank & retrieve docs.
- `router.py`: load `ai-config/task-routing.yaml`, classify task text, select minimal domains/skills/agents/approvals.
- `guard.py`: evaluate `PreToolUse` tool calls against `ai-config/permissions.yaml` (`allow` / `ask` / `deny`).
- `gates.py`: execute `ai-config/quality-gates.yaml` checks including built-in `secret_scan` and `diff_hygiene`.
- `report.py`: render secret-redacted Markdown execution reports under `artifacts/reports/`.
