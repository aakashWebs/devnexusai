# DevNexusAI IDE Compatibility Status

Date: 2026-12-28 | Framework Version: `2.0.0` | Branch: `feat/devnexusai-bootstrap`

## 1. Completed Stages (10/10)
1. Repository assessment: `artifacts/assessment/ide-agnostic-assessment.md`.
2. Core separation: existing `src/devnexus/{okf,router,guard,gates,report}.py` preserved as vendor-neutral core; `core/README.md` index added.
3. Unified configuration: `ai-config/devnexus.yaml`.
4. Adapter layer: 7 declarative manifests (`adapters/*/manifest.yaml`) + `src/devnexus/adapters.py` + `scripts/ide_sync.py`.
5. Capability detection: `detect` and `matrix` CLI commands working across all 7 IDEs.
6. Integration layer: `src/devnexus/integrations.py` (`integrations/README.md`) with 7 Protocol probes.
7. Security validation: `normalize_hook_payload()` + `format_hook_decision()` for Antigravity, Claude Code, Cline; fail-closed invalid `--format`; path containment + overwrite guard + LF output; least-privilege `tools` preserved on exported agents; `.claude/settings.json` deny list aligned with `permissions.yaml`.
8. Automated testing: `tests/adapters/test_adapters.py`, `tests/integration/test_integrations.py` + all existing tests (**39 passed in 5.91s**).
9. Documentation: all 10 files under `docs/`.
10. End-to-end validation: synced 50 native config files across 6 target IDEs (Antigravity canonical files untouched), passed `quality_gates.py` (6 pass, 0 fail, 2 skip), `validate_okf.py --strict` (0 errors, 0 warnings), `validate_config.py` (PASS), and addressed all high/medium findings from `code-reviewer` (`2a56a00c-1fc6-403a-a82f-c6720a2fa3d6`).

## 2. Adapter Implementation & Runtime Status

| IDE | Files Synced | Runtime Status | Supported / Partial / Unsupported / Not Verified |
| :--- | :--- | :--- | :--- |
| Google Antigravity | 0 (canonical intact) | `verified_active` | 10 / 0 / 0 / 0 |
| Cursor | 4 (`.cursor/rules/*.mdc`, `.cursor/mcp.json`) | `detected_unverified` | 4 / 4 / 1 / 1 |
| VS Code (Copilot) | 18 (`.github/copilot-instructions.md`, 4 agents, 12 skills, `.vscode/mcp.json`) | `detected_unverified` | 6 / 2 / 1 / 1 |
| Claude Code | 19 (`CLAUDE.md`, 4 agents, 12 skills, `.claude/settings.json`, `.mcp.json`) | `not_detected` | 9 / 0 / 0 / 1 |
| Windsurf | 2 (`.windsurf/rules/`, `.windsurf/workflows/`) | `not_detected` | 4 / 3 / 2 / 1 |
| Cline | 3 (`.clinerules/devnexusai.md`, workflow, `hooks/PreToolUse`) | `not_detected` | 5 / 2 / 2 / 1 |
| Roo Code | 4 (`.roo/rules/*`, `.roomodes`, `.roo/mcp.json`) | `not_detected` | 5 / 3 / 1 / 1 |

## 3. Integrations Probe Summary (`scripts/ide_sync.py integrations --json`)
- `git`: `verified` (`git 2.47.1.windows.1`; `feat/devnexusai-bootstrap`)
- `filesystem`: `verified` (workspace scoped)
- `git_hosts`: `cli_present` (`gh` present; unauth inside raw Python subprocess, authenticated via Antigravity plugin shell; `glab` missing)
- `testing`: `partial` (`pytest` available; `playwright` and `hercules` missing)
- `mcp`: `ide_managed` (4 project MCP stub files excluded from active count)
- `cicd`: `local_template_only` (`.gitlab-ci.yml`; remote run unverified)
- `docker`: `binary_present_unprobed`

## 4. Test & Security Evidence
- Baseline before refactor: `27 passed in 0.58s`.
- Final after refactor + review fixes: **`39 passed in 5.91s`** (`tests/adapters/`, `tests/integration/`, `tests/test_*.py`).
- `python scripts/quality_gates.py`: **PASS (`passed=6, failed=0, skipped=2`)**.
- `python scripts/validate_okf.py --strict`: **PASS (`files=11, concepts=10, errors=0, warnings=0`)**.
- `python scripts/validate_config.py`: **PASS**.
- Real payload hook tests: Antigravity (`deny`), Claude Code `Read`/`Bash` (`deny`), Cline `read_file`/`execute_command` (`cancel: true` on `deny` and `ask`), invalid `--format` (`decision: deny`, exit `0`).

## 5. Outstanding Limitations
- Live runtime testing pending for Cursor, VS Code Copilot, Claude Code, Windsurf, Cline, and Roo Code.
- `.clinerules/hooks/PreToolUse` is a POSIX `sh` script; Windows users need Git Bash/WSL or a `.cmd` wrapper if Cline invokes hooks natively on Windows.
- `code-reviewer` was not re-invoked after applying its requested fixes; automated tests verified all high/medium fixes.
- Changes remain uncommitted on `feat/devnexusai-bootstrap`.
