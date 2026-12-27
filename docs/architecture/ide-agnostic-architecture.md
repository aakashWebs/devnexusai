# IDE-Agnostic Architecture

DevNexusAI runs a **three-layer architecture** over the existing verified repository without duplicating core logic.

## 1. Vendor-Neutral Core
- Unified manifest: `ai-config/devnexus.yaml` (single source for version, adapters, agents, skills, routing, permissions, quality gates, required capabilities, and workflows).
- Engine: `src/devnexus/{okf,router,guard,gates,report}.py`.
- Rules, agents, skills: `AGENTS.md`, `.agents/agents/*.md` (4 core), `.agents/skills/*/SKILL.md` (12 skills).
- Knowledge: `knowledge/index.md` + OKF v0.3 concept docs.
- CLIs: `scripts/{orchestrate,validate_okf,retrieve_knowledge,quality_gates,validate_config,permission_guard,ide_sync}.py`.

## 2. IDE Adapter Layer
- Declarative specs: `adapters/<ide>/manifest.yaml` (7 IDEs: `antigravity`, `cursor`, `vscode`, `claude-code`, `windsurf`, `cline`, `roo-code`).
- Generator & detector: `src/devnexus/adapters.py` + `scripts/ide_sync.py`.
- Translates shared `AGENTS.md`, agents, skills, and `guard.py` hook decisions into each IDE's native format without modifying global user config files.

## 3. Integration Layer
- Protocol-based probes: `src/devnexus/integrations.py` (`MCP`, `Git`, `GitHost`, `Testing`, `Filesystem`, `CICD`, `Docker`).
- Run `python scripts/ide_sync.py integrations` for live local statuses.
- Never fabricates connectivity for missing CLIs (`glab`, `playwright`, `hercules`).

## Synchronization Rule
Edit only `AGENTS.md`, `.agents/`, `knowledge/`, and `ai-config/`. Regenerate native IDE configs with:
```powershell
python scripts/ide_sync.py sync --ide all
```
