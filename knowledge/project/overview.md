---
id: project-overview
type: Overview
title: DevNexusAI Overview
description: High-level purpose, scope, and core components of DevNexusAI.
domain: project
tags: [devnexusai, overview, antigravity, orchestration]
status: stable
stale_after: "2027-06-27T00:00:00Z"
sources:
  - id: blueprint-v1
    resource: DevNexusAI_End_to_End_Implementation_Blueprint.docx
    title: DevNexusAI End-to-End Implementation Blueprint v1.0
  - id: prd
    resource: specs/PRD/devnexusai-prd.md
    title: DevNexusAI PRD
generated:
  by: devnexusai-bootstrap/1.0
  at: "2026-12-27T18:15:00Z"
verified:
  - by: automated:phase1-assessment
    at: "2026-12-27T18:15:00Z"
related: [architecture-system-overview, project-glossary, adr-001-native-first]
---

# DevNexusAI Overview

DevNexusAI turns this repository into a self-contained AI-first software engineering environment built on Google Antigravity[^blueprint-v1].

## Core Modules
- Instructions: `AGENTS.md`, `GEMINI.md`
- Skills: `.agents/skills/*/SKILL.md` (12 reusable playbooks)
- Agents: `.agents/agents/*.md` (`planner`, `developer`, `qa-engineer`, `code-reviewer`)
- Knowledge: `knowledge/` (OKF v0.3 concept bundle)
- Config: `ai-config/{task-routing,permissions,quality-gates}.yaml`
- Engine: `src/devnexus/` + `scripts/` CLIs
- Enforcement: `.agents/hooks.json` (`PreToolUse`)

[^blueprint-v1]: DevNexusAI End-to-End Implementation Blueprint v1.0 (2026-12-27).
