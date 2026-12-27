# Cline Setup

- **Status**: `not_detected` (runtime not verified).
- **Generated files**: `.clinerules/devnexusai.md`, `.clinerules/workflows/devnexusai-task.md`, `.clinerules/hooks/PreToolUse` (`python scripts/permission_guard.py --format cline`).
- **Sync**: `python scripts/ide_sync.py sync --ide cline`.
- **Limitations & Fallbacks**:
  - Subagent delegation unsupported; run Planner → Developer → QA → Code Reviewer sequentially in one task.
  - Global `~/.cline/data/settings/cline_mcp_settings.json` is not edited automatically.
- **Troubleshooting**: On Unix/macOS run `chmod +x .clinerules/hooks/PreToolUse`.
