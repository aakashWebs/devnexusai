# Windsurf Setup

- **Status**: `not_detected` (runtime not verified).
- **Generated files**: `.windsurf/rules/devnexusai.md`, `.windsurf/workflows/devnexusai-task.md`.
- **Sync**: `python scripts/ide_sync.py sync --ide windsurf`.
- **Limitations & Fallbacks**:
  - Custom agents unsupported natively; roles are inlined in `.windsurf/rules/devnexusai.md`.
  - Global `~/.codeium/windsurf/mcp_config.json` is not edited automatically; add MCP servers manually if needed.
  - No `PreToolUse` hook synced; run `python scripts/quality_gates.py`.
- **Troubleshooting**: Restart Windsurf after updating global `mcp_config.json`.
