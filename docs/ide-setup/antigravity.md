# Google Antigravity Setup

- **Status**: `verified_active` (live runtime verified in this session).
- **Native paths**: `AGENTS.md`, `GEMINI.md`, `.agents/agents/*.md`, `.agents/skills/*/SKILL.md`, `.agents/hooks.json`.
- **MCP**: Configure globally at `~/.gemini/config/mcp_config.json` or inside `.agents/plugins/<name>/mcp_config.json` (do NOT create `.agents/mcp_config.json`).
- **Sync**: `python scripts/ide_sync.py sync --ide antigravity` (no-op; canonical files already live).
- **Verify**: `python scripts/validate_config.py`; `python scripts/quality_gates.py`.
- **Troubleshooting**: Reload workspace after adding new `.agents/agents/*.md` or `.agents/hooks.json`.
