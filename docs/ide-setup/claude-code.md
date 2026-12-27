# Claude Code Setup

- **Status**: `not_detected` (runtime not verified).
- **Generated files**: `CLAUDE.md`, `.claude/agents/*.md` (4 core agents), `.claude/skills/*/SKILL.md` (12 skills), `.claude/settings.json` (deny rules + `PreToolUse` hook using `--format claude-code`), `.mcp.json`.
- **Sync**: `python scripts/ide_sync.py sync --ide claude-code`.
- **Limitations & Fallbacks**:
  - Browser automation not verified; use Playwright MCP or Antigravity browser when needed.
- **Troubleshooting**: Confirm `python` is on PATH so `.claude/settings.json` hook command executes `scripts/permission_guard.py --format claude-code`.
