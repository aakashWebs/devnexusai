---
id: database-storage-policy
type: Policy
title: Database and Storage Policy
description: Current storage model (file-backed Markdown/YAML/JSON) and migration rules for future databases.
domain: database
tags: [database, storage, migration, read-only]
status: stable
stale_after: "2027-06-27T00:00:00Z"
sources:
  - id: blueprint-v1
    resource: DevNexusAI_End_to_End_Implementation_Blueprint.docx
    title: DevNexusAI Blueprint v1.0 Section 10
generated:
  by: devnexusai-bootstrap/1.0
  at: "2026-12-27T18:15:00Z"
verified:
  - by: automated:phase2-seed
    at: "2026-12-27T18:15:00Z"
related: [business-engineering-policy, adr-001-native-first]
---

# Database and Storage Policy

No SQL or vector database is configured in this repository yet. All state uses Git-tracked Markdown, YAML, and JSON files.

## Rules When a Database Is Added
- Default to read-only inspection on development databases.
- Schema changes and migrations (`alembic`, `prisma`, `flyway`) require explicit approval (`ask` hook).
- `DROP DATABASE`, `DROP TABLE`, and `TRUNCATE TABLE` are hard-denied by `guard.py`.
- Do not add a vector database until measured retrieval misses justify it.
