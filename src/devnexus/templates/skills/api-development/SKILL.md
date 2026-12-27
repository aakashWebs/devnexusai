---
name: api-development
description: Define and update API or CLI contracts, input validation, serialization, error responses, and versioning. Use when creating or changing external interfaces or script flags.
---

# API Development

## Context to Read
- `knowledge/api/cli-contracts.md`
- Existing endpoints/CLI scripts and callers.

## Steps
1. Define clear input/output schemas and exit/status codes.
2. Validate required fields and reject malformed inputs with actionable errors.
3. Maintain backward compatibility unless a breaking change is approved.
4. Update `knowledge/api/cli-contracts.md` when contracts change.

## Check
- Contract tests cover happy path, invalid input, and edge cases.
- No secrets or internal stack traces leaked in responses.
