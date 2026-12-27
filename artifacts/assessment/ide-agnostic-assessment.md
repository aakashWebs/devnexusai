# DevNexusAI IDE-Agnostic Assessment

Date: 2026-12-28
Baseline: `pytest -q` → **27 passed in 0.58s** (`feat/devnexusai-bootstrap`; uncommitted changes preserved).

## 1. Existing Component Reuse and Coupling Audit

| Component | IDE Coupling | Reuse Action |
| :--- | :--- | :--- |
| `src/devnexus/okf.py` | None | Reuse as vendor-neutral knowledge core |
| `src/devnexus/router.py` | None | Reuse as vendor-neutral router core |
| `src/devnexus/gates.py` | None | Reuse as vendor-neutral quality-gate core |
| `src/devnexus/report.py` | None | Reuse as vendor-neutral execution reporter |
| `src/devnexus/guard.py` | Docstring only (`PreToolUse` shape) | Keep `evaluate_tool_call()` intact; add IDE hook output translators in `src/devnexus/adapters.py` |
| `scripts/permission_guard.py` | Antigravity stdin/stdout contract | Preserve for `.agents/hooks.json`; add `--format antigravity\|cline\|claude-code` or reuse via adapter |
| `scripts/validate_config.py` | Hardcodes `GEMINI.md`, `.agents/*` | Keep existing checks; extend to validate `ai-config/devnexus.yaml` and `adapters/*/manifest.yaml` |
| `ai-config/*.yaml` | `permissions.yaml` cites `.agents/hooks.json` | Preserve; add `ai-config/devnexus.yaml` as single centralized manifest |
| `AGENTS.md` | Vendor-neutral | Single shared instruction source for all 7 adapters |
| `GEMINI.md` | Antigravity-only | Preserve untouched for Antigravity backward compatibility |
| `.agents/agents/*.md`, `.agents/skills/*/SKILL.md` | Native Antigravity paths | Treat as canonical shared source definitions until moved later; translate outward to other 6 IDEs |

## 2. Host IDE Environment Probe (2026-12-28)

- **Antigravity**: Active runtime verified in this session (rules, 12 skills, 4 subagents, `PreToolUse` hook, `StitchMCP`).
- **Cursor**: `~/.cursor` exists; `cursor` CLI not on PATH; AppData probe denied by sandbox (config dir detected, runtime not verified).
- **VS Code (Copilot)**: `code` CLI not found; AppData probe denied by sandbox (not verified).
- **Claude Code**: `claude` CLI and `~/.claude` not found (not verified).
- **Windsurf**: `windsurf` CLI and `~/.codeium/windsurf` not found (not verified).
- **Cline**: `~/.cline` not found (not verified).
- **Roo Code**: `~/.roo` not found (not verified).

## 3. Compatibility Gaps

- No unified manifest (`ai-config/devnexus.yaml`) linking core policies, registries, adapters, and compatibility requirements.
- No IDE detection or capability matrix generator.
- No native config generators for Cursor, VS Code Copilot, Claude Code, Windsurf, Cline, or Roo Code.
- No vendor-neutral integration interface layer (`src/devnexus/integrations.py`) wrapping MCP, Git/GitHub/GitLab, testing, filesystem, CI/CD, and Docker.
- `docs/` setup guides and compatibility matrix missing.

## 4. Refactoring Strategy (Zero Rebuild)

- Keep all existing working paths (`src/devnexus/`, `.agents/`, `AGENTS.md`, `GEMINI.md`, `ai-config/`, `knowledge/`, `scripts/`, `tests/`).
- Add declarative `adapters/<ide>/manifest.yaml` for all 7 IDEs + single generator/detector module `src/devnexus/adapters.py`.
- Add `src/devnexus/integrations.py` with Protocol-based interfaces and real local probes.
- Add `scripts/ide_sync.py` CLI (`detect`, `matrix`, `sync`, `integrations`).
- Add thin `core/README.md` and `integrations/README.md` index docs so the three-layer layout is clear without duplicating working Python files.
