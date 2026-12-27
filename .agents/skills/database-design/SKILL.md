---
name: database-design
description: Design schemas, migrations, indexes, query patterns, and data integrity constraints. Use when adding or modifying persistent data models or storage logic.
---

# Database Design

## Context to Read
- `knowledge/database/storage-policy.md`
- `ai-config/permissions.yaml`

## Steps
1. Confirm whether file-backed storage suffices before adding a database.
2. Inspect existing schema and migration history read-only first.
3. Make migrations reversible, indexed for real query paths, and safe for existing data.
4. Request explicit approval before running shared or destructive migrations; never run `DROP DATABASE`/`DROP TABLE` or touch production.

## Check
- Compatibility with existing readers/writers verified.
- Rollback and constraint tests documented.
