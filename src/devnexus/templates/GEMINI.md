# DevNexusAI Antigravity-Specific Guidance

Applies alongside `AGENTS.md`. Do not duplicate shared rules here.

## Native Discovery Paths
- Rules: `AGENTS.md`, `GEMINI.md` (loaded automatically up to repo root).
- Skills: `.agents/skills/<name>/SKILL.md` (progressive disclosure; read on demand).
- Hooks: `.agents/hooks.json` (`PreToolUse` runs `devnexus guard`).
- Custom subagents: `.agents/agents/*.md` (reload workspace/new session for auto-discovery).
- MCP config: `~/.gemini/config/mcp_config.json` or `.agents/plugins/<name>/mcp_config.json` (not `.agents/mcp_config.json`).

## Shell Notes (Windows PowerShell 5.1)
- Do not use `&&` or `||` in PowerShell 5.1; chain with `;` and check `$LASTEXITCODE`.
- Run commands sandboxed first; only bypass sandbox when genuinely required.
