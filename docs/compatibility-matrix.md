# IDE Compatibility Matrix

Date: 2026-12-28 | Source: `adapters/*/manifest.yaml` (`python scripts/ide_sync.py matrix`).

| IDE | Runtime Status | Delegation | Custom Agents | Skills | Rules | MCP | Hooks | Terminal | Browser | Files | Permissions |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Google Antigravity | `verified_active` | supported | supported | supported | supported | supported | supported | supported | supported | supported | supported |
| Cursor | `detected_unverified` | partial | partial | partial | supported | supported | unsupported | supported | not_verified | supported | partial |
| VS Code (Copilot) | `detected_unverified` | partial | supported | supported | supported | supported | unsupported | supported | not_verified | supported | partial |
| Claude Code | `not_detected` | supported | supported | supported | supported | supported | supported | supported | not_verified | supported | supported |
| Windsurf | `not_detected` | partial | unsupported | partial | supported | supported | unsupported | supported | not_verified | supported | partial |
| Cline | `not_detected` | unsupported | unsupported | partial | supported | supported | supported | supported | not_verified | supported | partial |
| Roo Code | `not_detected` | partial | supported | partial | supported | supported | unsupported | supported | not_verified | supported | partial |

Status legend:
- `supported`: native mechanism verified in official docs (and live for Antigravity).
- `partial`: mapped via rules/workflows/mode picker fallback.
- `unsupported`: no native mechanism; use documented fallback (`scripts/quality_gates.py`, sequential execution, etc.).
- `not_verified`: not tested in the target IDE runtime.
