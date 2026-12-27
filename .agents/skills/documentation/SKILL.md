---
name: documentation
description: Create and update project documentation, ADRs, OKF knowledge items, and operational runbooks. Use after verified code changes or when documenting decisions and workflows.
---

# Documentation

## Context to Read
- `knowledge/index.md`, changed code, and source specs/decisions.

## Steps
1. Keep docs concise, factual, and traced to real code or approved sources.
2. Format `knowledge/` concept files with valid OKF v0.3 YAML frontmatter (`type`, `id`, `status`, `stale_after`, `sources`, `verified`).
3. Update `knowledge/index.md` when adding or retiring concepts.
4. Never duplicate bulky docs inside skills or `AGENTS.md`.

## Check
- `python scripts/validate_okf.py` passes with 0 errors.
- Referenced paths and CLI flags match actual files.
