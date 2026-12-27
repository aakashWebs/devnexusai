# DevNexusAI Knowledge Index

Non-concept index file (no OKF `type` field). Lists all OKF v0.3 concept documents.

Spec reference: Open Knowledge Format v0.3 (`https://github.com/open-knowledge-format/open-knowledge-format`, checked 2026-12-27).

## Retrieval Procedure
1. Read this index or run `python scripts/retrieve_knowledge.py "<query>"`.
2. Open only linked, relevant docs and referenced `specs/` files.
3. Check `status`, `stale_after`, `sources`, and `verified`.
4. Prefer `stable` over `draft`/`deprecated`/`expired`; surface conflicts instead of guessing.
5. Cite exact retrieved paths in `artifacts/reports/`.

## Domains
- **Project**: [project/overview.md](project/overview.md), [project/glossary.md](project/glossary.md)
- **Business**: [business/engineering-policy.md](business/engineering-policy.md)
- **Architecture**: [architecture/system-overview.md](architecture/system-overview.md)
- **Database**: [database/storage-policy.md](database/storage-policy.md)
- **API**: [api/cli-contracts.md](api/cli-contracts.md)
- **Integrations**: [integrations/tooling-status.md](integrations/tooling-status.md)
- **Decisions**: [decisions/adr-001-native-first.md](decisions/adr-001-native-first.md), [decisions/adr-002-okf-v03.md](decisions/adr-002-okf-v03.md)
- **Operations**: [operations/runbook.md](operations/runbook.md)

## Source Specs
- `specs/PRD/devnexusai-prd.md`
- `specs/FRD/devnexusai-frd.md`
- `specs/user-stories/core-stories.md`
- `specs/acceptance-criteria/completion-criteria.md`
