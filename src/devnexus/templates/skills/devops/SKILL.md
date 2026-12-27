---
name: devops
description: Prepare and validate CI/CD pipelines, container configs, hooks, and deployment workflows. Use when editing .gitlab-ci.yml, .agents/hooks.json, or runtime automation.
---

# DevOps

## Context to Read
- `.gitlab-ci.yml`, `ai-config/quality-gates.yaml`, `knowledge/integrations/tooling-status.md`.

## Steps
1. Use least-privilege tokens and never commit secrets or credentials.
2. Keep pipelines aligned with local `scripts/quality_gates.py` checks.
3. Validate YAML/JSON syntax locally before claiming readiness; mark remote runs unverified until executed on the target CI.
4. Require explicit approval before remote pushes, MR changes, CI secret changes, or production deploys.

## Check
- `python scripts/validate_config.py` passes.
- Unverified external steps clearly listed.
