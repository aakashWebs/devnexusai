---
name: security-audit
description: Review authentication, authorization, input validation, hooks, secrets handling, and dependencies. Use for security-sensitive changes, permission policies, or CI/hook updates.
---

# Security Audit

## Context to Read
- `ai-config/permissions.yaml`, `.agents/hooks.json`, `src/devnexus/guard.py`.
- Diff of security-sensitive files and dependency manifests.

## Steps
1. Check for hardcoded secrets, tokens, keys, or unsafe `.env` access.
2. Check trust boundaries: path traversal, command injection, unvalidated YAML/JSON/input.
3. Verify hook/permission controls deny prohibited actions and exit 0 with valid protojson.
4. Report severity, exploit path, and concrete remediation.

## Check
- `pytest tests/test_guard.py` and `secret_scan` gate pass.
- No security control weakened or bypassed.
