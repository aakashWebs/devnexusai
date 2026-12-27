# Integrations Verification Report

Date: 2026-12-27

| Integration | Checked Interface | Status | Evidence / Notes | Least-Privilege / Fallback |
| :--- | :--- | :--- | :--- | :--- |
| Git | `git --version`, `git status` | Verified | `git 2.47.1.windows.1`; local repo on branch `feat/devnexusai-bootstrap`; no remote | Push to `main` / force push denied by hook; remote push asks approval |
| Filesystem | Native file tools + Python `pathlib` | Verified | Read/write inside `<workspace-root>` works | `.env`, `.pem`, `.key`, `id_rsa`, `credentials.json` denied by hook |
| Python / pytest | `python --version`, `pytest` | Verified | Python 3.13.0; `yaml`, `pytest`, `jsonschema`, `requests` present | Zero new installs required |
| Node / pnpm | `node --version`, `Get-Command` | Verified | Node v22.19.0; `npm`, `npx`, `pnpm` present | Package installs gated by `ask` hook |
| Docker | `Get-Command docker` | Binary present | `docker.exe` on PATH; daemon not probed | No container commands executed |
| StitchMCP | Session tool declarations | Session-connected | Listed in Antigravity MCP servers | Global `mcp_config.json` not readable from sandbox (expected boundary) |
| GitLab (`glab`) | `Get-Command glab` | Unavailable | CLI not found; no git remote configured | `.gitlab-ci.yml` validated locally as YAML only; live CI unverified |
| Playwright | `Get-Command playwright`, Python import | Unavailable | Neither CLI nor Python package installed | Use Antigravity `browser` subagent for UI checks; do not install without approval |
| Hercules | `Get-Command hercules` | Unavailable | CLI not found on PATH | Author FRD-driven tests in `pytest` until Hercules interface is provided |

## MCP Config Schema Verification
- Per local Antigravity docs (`agy-customizations/docs/mcp_servers.md`), Antigravity loads `mcp_config.json` from `~/.gemini/config/mcp_config.json` or `plugins/<name>/mcp_config.json` — NOT directly from `.agents/mcp_config.json`.
- No unverified or fabricated `.agents/mcp_config.json` was created.
