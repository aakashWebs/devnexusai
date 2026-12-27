---
id: project-glossary
type: Glossary
title: DevNexusAI Glossary
description: Shared terminology used across specs, skills, agents, and reports.
domain: project
tags: [glossary, terms, okf, antigravity]
status: stable
stale_after: "2027-06-27T00:00:00Z"
sources:
  - id: blueprint-v1
    resource: DevNexusAI_End_to_End_Implementation_Blueprint.docx
    title: DevNexusAI End-to-End Implementation Blueprint v1.0
generated:
  by: devnexusai-bootstrap/1.0
  at: "2026-12-27T18:15:00Z"
verified:
  - by: automated:phase2-seed
    at: "2026-12-27T18:15:00Z"
related: [project-overview, adr-002-okf-v03]
---

# Glossary

- **OKF**: Open Knowledge Format (v0.3) — Markdown + YAML frontmatter knowledge bundle where `type` is the only required field.
- **Skill**: Progressive-disclosure playbook under `.agents/skills/<name>/SKILL.md`.
- **Specialist Agent**: Bounded worker role under `.agents/agents/<name>.md`.
- **Task Route**: Mapping in `ai-config/task-routing.yaml` from task type to knowledge domains, skills, agents, and approvals.
- **Quality Gate**: Automated check defined in `ai-config/quality-gates.yaml` (pass, fail, or skipped with reason).
- **PreToolUse Hook**: Lifecycle hook in `.agents/hooks.json` that returns `allow`, `ask`, or `deny` before a tool runs.
- **Execution Report**: Audit record saved under `artifacts/reports/` without secrets.
