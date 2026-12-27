---
id: business-engineering-policy
type: Policy
title: Engineering and Safety Policy
description: Approved rules for autonomous execution, approvals, and prohibited actions.
domain: business
tags: [policy, safety, permissions, approvals]
status: stable
stale_after: "2027-06-27T00:00:00Z"
sources:
  - id: blueprint-v1
    resource: DevNexusAI_End_to_End_Implementation_Blueprint.docx
    title: DevNexusAI Blueprint Sections 11 and 15
  - id: permissions-yaml
    resource: ai-config/permissions.yaml
    title: DevNexusAI Permissions Policy
generated:
  by: devnexusai-bootstrap/1.0
  at: "2026-12-27T18:15:00Z"
verified:
  - by: automated:phase2-seed
    at: "2026-12-27T18:15:00Z"
related: [operations-runbook, architecture-system-overview]
---

# Engineering and Safety Policy

- Automatic inside workspace: read, scoped edit, local test/lint, local working branch[^blueprint-v1].
- Approval required: dependency install/lockfile edits, shared DB migrations, remote push/MR, CI secrets.
- Prohibited: secret/credential reads, destructive deletes, `DROP DATABASE`/`DROP TABLE`, push to `main`, force push, production deploy.
- Text rules alone are not security controls; enforce via `.agents/hooks.json` and `src/devnexus/guard.py`.

[^blueprint-v1]: DevNexusAI Blueprint v1.0, sections 11 and 15.
