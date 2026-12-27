---
name: architecture-design
description: Design module boundaries, data flow, integration points, and ADRs for substantial changes or refactors. Use when adding new components, changing interfaces, or refactoring across modules.
---

# Architecture Design

## Context to Read
- `knowledge/architecture/system-overview.md`
- `knowledge/decisions/`

## Steps
1. Map affected modules, callers, and data boundaries.
2. Prefer existing patterns, stdlib, and installed dependencies over new abstractions.
3. Document tradeoffs and non-goals concisely; add an ADR in `knowledge/decisions/` if the decision is durable.
4. Define clear acceptance checks before implementation.

## Check
- Smallest design that satisfies requirements.
- Existing contracts and failure modes preserved.
