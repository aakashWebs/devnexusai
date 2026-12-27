# Roo Code Setup

- **Status**: `not_detected` (runtime not verified).
- **Generated files**: `.roo/rules/devnexusai.md`, `.roo/rules/devnexusai-skills.md`, `.roomodes` (YAML with 4 scoped custom modes), `.roo/mcp.json`.
- **Sync**: `python scripts/ide_sync.py sync --ide roo-code`.
- **Limitations & Fallbacks**:
  - No `PreToolUse` hook synced; tool access is restricted via `.roomodes` `groups` and `fileRegex`, plus `python scripts/quality_gates.py`.
  - Skills are indexed in `.roo/rules/devnexusai-skills.md` pointing to `.agents/skills/*/SKILL.md`.
- **Troubleshooting**: Ensure `.roomodes` stays valid YAML (`python -c "import yaml; yaml.safe_load(open('.roomodes'))"`).
