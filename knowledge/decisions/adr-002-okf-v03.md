---
id: adr-002-okf-v03
type: ADR
title: "ADR-002: Adopt Open Knowledge Format v0.3 Subset"
description: Use OKF v0.3-compatible YAML frontmatter with type, provenance, lifecycle status, and freshness deadlines.
domain: decisions
tags: [adr, okf, knowledge, metadata]
status: stable
stale_after: "2027-12-27T00:00:00Z"
sources:
  - id: okf-repo
    resource: https://github.com/open-knowledge-format/open-knowledge-format
    title: Open Knowledge Format Specification (checked 2026-12-27)
generated:
  by: devnexusai-bootstrap/1.0
  at: "2026-12-27T18:15:00Z"
verified:
  - by: automated:phase2-seed
    at: "2026-12-27T18:15:00Z"
related: [project-glossary, architecture-system-overview]
---

# ADR-002: Adopt Open Knowledge Format v0.3 Subset

- **Decision**: Format all concept files under `knowledge/` with YAML frontmatter containing required `type` plus `id`, `title`, `description`, `domain`, `tags`, `status`, `stale_after`, `sources`, `generated`, `verified`, and `related`.
- **Why**: Matches official OKF v0.3 spec (checked 2026-12-27) while keeping `knowledge/index.md` as a non-concept file (no `type`).
- **Validation**: `scripts/validate_okf.py` enforces non-empty `type`, valid `status`, valid RFC 3339 `stale_after`, and resolves `related` IDs. Does not claim formal third-party OKF certification beyond these checked rules.
