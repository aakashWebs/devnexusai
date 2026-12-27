---
id: adr-001-native-first
type: ADR
title: "ADR-001: Native Antigravity First, Zero Extra Server"
description: Use native Antigravity rules, skills, hooks, and subagents with minimal Python CLIs instead of a separate orchestration server.
domain: decisions
tags: [adr, architecture, antigravity, simplicity]
status: stable
stale_after: "2027-12-27T00:00:00Z"
sources:
  - id: blueprint-v1
    resource: DevNexusAI_End_to_End_Implementation_Blueprint.docx
    title: DevNexusAI Blueprint v1.0
generated:
  by: devnexusai-bootstrap/1.0
  at: "2026-12-27T18:15:00Z"
verified:
  - by: automated:phase2-seed
    at: "2026-12-27T18:15:00Z"
related: [architecture-system-overview, project-overview]
---

# ADR-001: Native Antigravity First, Zero Extra Server

- **Decision**: Build DevNexusAI using native `.agents/` customizations (`skills/`, `agents/`, `hooks.json`), `AGENTS.md`/`GEMINI.md`, and thin stdlib+PyYAML Python scripts in `src/devnexus/` + `scripts/`.
- **Why**: Blueprint prioritizes speed, zero unnecessary dependencies, and no separate orchestration server.
- **Tradeoff**: Routing CLI is deterministic keyword-based rather than an LLM daemon; the Antigravity coordinator agent combines CLI output with contextual judgment.
- **Consequence**: Start with 4 core agents (`planner`, `developer`, `qa-engineer`, `code-reviewer`); map remaining 4 roles to skills until volume justifies extra subagents.
