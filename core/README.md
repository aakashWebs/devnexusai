# DevNexusAI Vendor-Neutral Core

Single source of truth lives in existing paths (no duplicated modules):
- **Orchestrator & Router**: `src/devnexus/router.py`, `scripts/orchestrate.py`, `ai-config/task-routing.yaml`
- **Agents**: `.agents/agents/{planner,developer,qa-engineer,code-reviewer}.md`
- **Skills**: `.agents/skills/*/SKILL.md` (12 skills)
- **Knowledge**: `src/devnexus/okf.py`, `knowledge/index.md`, `scripts/validate_okf.py`, `scripts/retrieve_knowledge.py`
- **Security**: `src/devnexus/guard.py`, `ai-config/permissions.yaml`, `scripts/permission_guard.py`
- **Quality & Reporting**: `src/devnexus/gates.py`, `src/devnexus/report.py`, `ai-config/quality-gates.yaml`, `scripts/quality_gates.py`
- **Unified Manifest**: `ai-config/devnexus.yaml`
- **IDE Adapter Engine**: `src/devnexus/adapters.py`, `adapters/*/manifest.yaml`, `scripts/ide_sync.py`
