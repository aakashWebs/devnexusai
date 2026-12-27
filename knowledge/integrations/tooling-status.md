---
id: integrations-tooling-status
type: Integration
title: External Integrations and Tooling Status
description: Verified availability and fallbacks for Git, GitHub, Filesystem, Python, Node, Docker, MCP, GitLab, Playwright, and Hercules.
domain: integrations
tags: [integrations, mcp, github, gitlab, playwright, hercules, git]
status: stable
stale_after: "2027-03-27T00:00:00Z"
sources:
  - id: assessment
    resource: artifacts/assessment/repository-assessment.md
    title: Repository Assessment
generated:
  by: devnexusai-bootstrap/1.0
  at: "2026-12-27T18:15:00Z"
verified:
  - by: automated:phase1-assessment
    at: "2026-12-27T18:15:00Z"
  - by: live:gh-api-user
    at: "2026-12-27T18:30:00Z"
related: [operations-runbook, business-engineering-policy]
---

# External Integrations and Tooling Status

| Integration | Status | Interface / Version | Fallback / Constraint |
| :--- | :--- | :--- | :--- |
| Git | Verified | `git` 2.47.1 (local repo, no remote) | Local branch `feat/devnexusai-bootstrap`; remote push approval-gated |
| GitHub (`gh`) | Verified | `gh` CLI authenticated (scopes: `repo, read:org, gist, workflow`; live-checked via `gh api user --jq .login`) | PR/issue/repo ops available via `gh` |
| Filesystem | Verified | Antigravity native tools + Python stdlib | Workspace-scoped; secrets blocked by hook |
| Python / pytest | Verified | Python 3.13.0, `pytest`, `pyyaml`, `jsonschema`, `requests` | Primary runtime for scripts and tests |
| Node / pnpm | Verified | Node v22.19.0, `npm`, `npx`, `pnpm` | Available if frontend tasks arise |
| Docker | Binary found | `docker.exe` on PATH | Daemon not probed; do not assume running |
| StitchMCP | Session-connected | Native MCP server (lazy tools) | Available for UI design; global `mcp_config.json` sandbox-protected |
| GitLab (`glab`) | Unavailable | Not installed; no git remote | `.gitlab-ci.yml` validated locally as YAML only |
| Playwright | Unavailable | CLI & Python package not installed | Use Antigravity `browser` subagent for live UI verification until approved install |
| Hercules | Unavailable | CLI not found on PATH | FRD-driven tests written as pytest suites until Hercules CLI/API is provided |
