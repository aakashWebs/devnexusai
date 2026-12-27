# Cursor Setup

- **Status**: `detected_unverified` (`~/.cursor` present; live IDE not verified).
- **Generated files**: `.cursor/rules/devnexusai.mdc` (`alwaysApply: true`), `.cursor/rules/devnexusai-agents.mdc`, `.cursor/rules/devnexusai-skills.mdc`, `.cursor/mcp.json`.
- **Sync**: `python scripts/ide_sync.py sync --ide cursor`.
- **Limitations & Fallbacks**:
  - No native `PreToolUse` hooks synced; run `python scripts/quality_gates.py` and keep Cursor approvals enabled.
  - Specialist roles and skills are surfaced via `.mdc` rules pointing to `.agents/skills/*/SKILL.md`.
- **Troubleshooting**: Confirm rule files use `.mdc` extension with YAML frontmatter (plain `.md` in `.cursor/rules/` is ignored).
