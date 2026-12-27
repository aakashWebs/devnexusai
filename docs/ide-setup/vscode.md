# Visual Studio Code (GitHub Copilot) Setup

- **Status**: `detected_unverified` (`~/.vscode` present; live IDE not verified).
- **Generated files**: `.github/copilot-instructions.md`, `.github/agents/*.agent.md` (4 core agents), `.github/skills/*/SKILL.md` (12 skills), `.vscode/mcp.json`.
- **Sync**: `python scripts/ide_sync.py sync --ide vscode`.
- **Limitations & Fallbacks**:
  - No native `PreToolUse` hook synced; rely on VS Code approval prompts and `python scripts/quality_gates.py`.
  - Switch specialist agents via Copilot Chat mode dropdown.
- **Troubleshooting**: Verify `github.copilot.chat.codeGeneration.useInstructionFiles` is enabled in VS Code settings.
