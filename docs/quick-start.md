# DevNexusAI Quick Start Guide

This guide covers both the **currently working Antigravity setup** and the **`devnexus` CLI workflow** (`0.1.0`).

## CLI Workflow (`devnexus` `0.1.0`)

> **Status**: All `devnexus` commands below are **implemented and tested locally** (`0.1.0`). Install from a local checkout with `pipx install .` today, or via `pipx install devnexusai` once the `v0.1.0` PyPI release completes.

```bash
# Install DevNexusAI from local checkout (or `pipx install devnexusai` after PyPI release)
pipx install .

# Navigate to an existing project
cd my-project

# Initialize DevNexusAI starter files (never overwrites existing files)
devnexus init

# Configure IDE adapter files
devnexus setup

# Check installation and project health
devnexus doctor

# Analyse the project
devnexus analyse
```

### Status Mapping

| Command | Status | Notes |
| :--- | :--- | :--- |
| `pipx install devnexusai` | Automated on `v0.1.0` tag | Configured via `.github/workflows/publish.yml`; use `pipx install .` locally until tagged & published. |
| `devnexus init` | Implemented | Copies 32 bundled starter templates via `importlib.resources` (never overwrites without `--force`). |
| `devnexus setup` | Implemented | Generates native IDE configs across 7 adapters (`--ide <id\|all>`). |
| `devnexus doctor` | Implemented | Checks Python >= 3.11, project config/OKF, IDE detection, and integrations. |
| `devnexus analyse` | Implemented | Detects project stacks/manifests/tests and optionally routes `--task`. |

---

## Working Setup Today (Google Antigravity)

Google Antigravity is the live-verified IDE (`verified_active`). See also [ide-setup/antigravity.md](ide-setup/antigravity.md).

### 1. Prerequisites

- Python 3.11+ (tested on Python 3.13.0)
- `pyyaml` and `pytest`
- Git

Install Python dependencies if needed (approval-gated by hook):

```powershell
python -m pip install pyyaml pytest
```

### 2. Open the Repository in Antigravity

Antigravity reads these paths automatically:

- `AGENTS.md` and `GEMINI.md` (rules)
- `.agents/agents/*.md` (4 specialist agents: `planner`, `developer`, `qa-engineer`, `code-reviewer`)
- `.agents/skills/*/SKILL.md` (12 reusable skills)
- `.agents/hooks.json` (`PreToolUse` hook calling `scripts/permission_guard.py`)

MCP note: Configure MCP globally in `~/.gemini/config/mcp_config.json` or inside `.agents/plugins/<name>/mcp_config.json`. Do not create `.agents/mcp_config.json`.

If you add new `.agents/agents/*.md` files or edit `.agents/hooks.json`, reload the workspace or start a new session.

### 3. Verify the Installation

Run these commands from the repository root (PowerShell 5.1 uses `;`, not `&&`):

```powershell
python scripts/validate_okf.py --strict
python scripts/validate_config.py
python scripts/ide_sync.py detect
python scripts/ide_sync.py integrations
python scripts/quality_gates.py
pytest -q
```

Expected results:
- `validate_okf.py --strict`: `PASS` with 0 errors and 0 warnings
- `validate_config.py`: `PASS`
- `quality_gates.py`: `PASS` (external `playwright` and `gitlab-ci` gates are skipped when unavailable)
- `pytest -q`: all tests pass

### 4. (Optional) Sync Other IDEs

To preview or generate native config files for Cursor, VS Code, Claude Code, Windsurf, Cline, or Roo Code:

```powershell
python scripts/ide_sync.py matrix
python scripts/ide_sync.py sync --ide all --dry-run
python scripts/ide_sync.py sync --ide cursor
```

See [compatibility-matrix.md](compatibility-matrix.md) and `docs/ide-setup/` for each IDE's limits and status.

---

## How to Submit Tasks to DevNexusAI

### Option A: Chat Prompt in Antigravity

State your goal directly in Antigravity chat:

- Feature: `Add input validation to the report exporter.`
- Bug fix: `Fix the wrong exit code when config validation fails.`
- Review: `Review the current diff for security issues and missing tests.`
- Tests: `Add pytest regression tests for secret path blocking.`
- Docs: `Update the CLI docs to match scripts/ide_sync.py.`

DevNexusAI classifies the request, checks [../knowledge/index.md](../knowledge/index.md), activates matching skills under `.agents/skills/`, delegates to specialist agents when helpful, runs quality gates, and writes a report under `artifacts/reports/`.

### Option B: CLI Planning Script

Preview the routing plan or save a task report before editing code:

```powershell
# Classify only
python scripts/orchestrate.py classify "Fix secret redaction in reports"

# Print full routing plan
python scripts/orchestrate.py plan "Add --format validation tests"

# Save report under artifacts/reports/TASK-001.md
python scripts/orchestrate.py plan "Update README and quick start" --task-id TASK-001 --write-report
```

## Next Steps

- Read [../README.md](../README.md) for the full overview.
- Read [developer-guide.md](developer-guide.md) for daily workflows.
- Read [../knowledge/api/cli-contracts.md](../knowledge/api/cli-contracts.md) for script flags and outputs.
- Read [../knowledge/operations/runbook.md](../knowledge/operations/runbook.md) for troubleshooting.
