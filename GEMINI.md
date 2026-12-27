# DevNexusAI Antigravity-Specific Guidance

Applies alongside `AGENTS.md`. Do not duplicate shared rules here.

## Native Discovery Paths (Verified)
- Rules: `AGENTS.md`, `GEMINI.md` (loaded automatically up to repo root).
- Skills: `.agents/skills/<name>/SKILL.md` (progressive disclosure; read on demand).
- Hooks: `.agents/hooks.json` (`PreToolUse` runs `scripts/permission_guard.py`).
- Custom subagents: `.agents/agents/<name>.md` (requires reload/new session for auto-discovery; use `define_subagent`/`invoke_subagent` in-session if not yet listed).
- MCP config: `~/.gemini/config/mcp_config.json` or `.agents/plugins/<name>/mcp_config.json` (not `.agents/mcp_config.json`).

## Shell Notes (Windows PowerShell 5.1)
- Do not use `&&` or `||` in PowerShell 5.1; chain with `;` and check `$LASTEXITCODE`.
- Use `python` (Python 3.13) for DevNexusAI scripts and `pytest` for tests.
- Run commands sandboxed first; only bypass sandbox if a command genuinely requires network or package installs.
- Avoid parallel edits to the same file; assign distinct file scopes to subagents.
