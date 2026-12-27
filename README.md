# DevNexusAI

DevNexusAI is an AI-first software engineering orchestration framework. It adds shared rules, specialist agents, reusable skills, structured knowledge, security guards, and quality checks directly to a repository.

It starts with **Google Antigravity** (live-verified) and uses a vendor-neutral core to generate native config files for 6 more AI IDEs.

## Why Developers Should Use It

- **Consistent workflow**: Every task follows the same steps—classify, retrieve context, plan, build, test, review, and report.
- **Safer AI actions**: Hooks and policy rules block secret reads, destructive commands, force pushes, and production deploys.
- **Shared project memory**: Validated knowledge docs (`knowledge/`) keep AI agents grounded in real code and decisions.
- **One source of truth**: Edit core files once and sync native configs across supported IDEs.
- **No extra server**: Uses native IDE features and small local Python scripts.

## Key Features and Benefits

- **Unified manifest** ([ai-config/devnexus.yaml](ai-config/devnexus.yaml)): Defines version (`2.0.0`), agents, skills, adapters, and workflows.
- **Task routing** ([ai-config/task-routing.yaml](ai-config/task-routing.yaml)): Routes 8 task types (`feature`, `bug_fix`, `refactoring`, `code_review`, `testing`, `documentation`, `database`, `devops`).
- **4 specialist agents** (`.agents/agents/`): `planner`, `developer`, `qa-engineer`, `code-reviewer`.
- **12 reusable skills** (`.agents/skills/`): Focused playbooks loaded only when a task matches.
- **OKF v0.3 knowledge bundle** ([knowledge/index.md](knowledge/index.md)): Ranked search with status and freshness warnings.
- **Permission guard** ([ai-config/permissions.yaml](ai-config/permissions.yaml) + [scripts/permission_guard.py](scripts/permission_guard.py)): Enforces `allow`, `ask`, and `deny` rules.
- **Quality gates** ([ai-config/quality-gates.yaml](ai-config/quality-gates.yaml)): Runs syntax, OKF, config, pytest, secret-scan, and diff checks.
- **Execution reports** (`artifacts/reports/`): Saves redacted summaries of completed runs.
- **IDE sync** ([scripts/ide_sync.py](scripts/ide_sync.py)): Detects IDEs, prints capability matrix, probes integrations, and generates adapter files.

## Supported AI IDEs

Full capability details live in [docs/compatibility-matrix.md](docs/compatibility-matrix.md).

| IDE | Runtime Status | Setup Guide |
| :--- | :--- | :--- |
| Google Antigravity | `verified_active` | [docs/ide-setup/antigravity.md](docs/ide-setup/antigravity.md) |
| Cursor | `detected_unverified` | [docs/ide-setup/cursor.md](docs/ide-setup/cursor.md) |
| VS Code (Copilot) | `detected_unverified` | [docs/ide-setup/vscode.md](docs/ide-setup/vscode.md) |
| Claude Code | `not_detected` | [docs/ide-setup/claude-code.md](docs/ide-setup/claude-code.md) |
| Windsurf | `not_detected` | [docs/ide-setup/windsurf.md](docs/ide-setup/windsurf.md) |
| Cline | `not_detected` | [docs/ide-setup/cline.md](docs/ide-setup/cline.md) |
| Roo Code | `not_detected` | [docs/ide-setup/roo-code.md](docs/ide-setup/roo-code.md) |

Only **Google Antigravity** is verified live in this repository. Other adapters generate native config files from `adapters/*/manifest.yaml` and still need live runtime testing in each IDE.

## Prerequisites

- **Python 3.11+** (tested with Python 3.13.0)
- **Python packages**: `pyyaml`, `pytest` (optional: `jsonschema`, `requests`)
- **Git** (tested with `git 2.47.1`)
- **Optional tools**: `gh` (GitHub CLI), `docker`, Node.js / `pnpm`
- **Not installed yet**: `glab`, `playwright`, and `hercules` (see [knowledge/integrations/tooling-status.md](knowledge/integrations/tooling-status.md))

## Installation and Quick Setup

```powershell
# Recommended (once published on PyPI)
pipx install devnexusai

# From local checkout (works today)
pipx install .
# Or with pip in a virtual environment
python -m pip install .
```

> **Release status**: `devnexusai` (`0.1.0`) is packaged and validated locally (`build`, `twine check --strict`, `pip-audit`, `pipx install`). First PyPI publish runs automatically via [`.github/workflows/publish.yml`](.github/workflows/publish.yml) once Trusted Publishing is enabled on PyPI and tag `v0.1.0` is pushed.

### Repository Scripts (No Package Install Needed)

1. Open this repository in Google Antigravity (or another supported IDE).
2. Install required Python packages if missing:

   ```powershell
   python -m pip install pyyaml pytest
   ```

3. Verify the setup:

   ```powershell
   python scripts/validate_okf.py --strict
   python scripts/validate_config.py
   python scripts/quality_gates.py
   pytest -q
   ```

4. See [docs/quick-start.md](docs/quick-start.md) for the full setup guide.

## How to Use DevNexusAI

1. **Describe your task** in chat (or run `python scripts/orchestrate.py plan "<task>"`).
2. **Classify & route**: DevNexusAI matches the request against [ai-config/task-routing.yaml](ai-config/task-routing.yaml).
3. **Retrieve context**: Relevant docs are pulled from [knowledge/index.md](knowledge/index.md), flagging any `draft`, `deprecated`, `expired`, or stale entries.
4. **Apply skills & agents**: Matching skills load from `.agents/skills/`; work delegates to `planner`, `developer`, `qa-engineer`, or `code-reviewer` when useful.
5. **Run checks**: Hooks gate risky actions; [scripts/quality_gates.py](scripts/quality_gates.py) verifies syntax, docs, config, tests, and secrets.
6. **Review report**: Run outputs are saved under `artifacts/reports/` (and `artifacts/test-results/quality-gates-latest.json`).

## How DevNexusAI Works

DevNexusAI coordinates a small team of AI specialists using shared rules, reusable skills, and quality gates.

### AI Engineering Team

Only **4 specialist agents** exist as standalone agent files under `.agents/agents/` today. The other roles are **skill-mapped** (no separate agent file yet) and run inside the existing agents as defined in [ai-config/task-routing.yaml](ai-config/task-routing.yaml).

| Role | Status | Where It Lives | Responsibilities |
| :--- | :--- | :--- | :--- |
| **Planner** | Implemented agent | `.agents/agents/planner.md` | Analyses requirements and creates an ordered implementation plan with risks and acceptance criteria. |
| **Architect** | Skill-mapped (no standalone agent) | `.agents/skills/architecture-design/SKILL.md` (and `database-design`) inside `planner` / `developer` | Reviews system architecture, technical decisions, module boundaries, and database impact. |
| **Developer** | Implemented agent | `.agents/agents/developer.md` | Implements backend, frontend, and other scoped code changes plus unit tests. |
| **QA Engineer** | Implemented agent | `.agents/agents/qa-engineer.md` | Generates test cases, executes tests, and validates functionality without editing production code. |
| **Code Reviewer** | Implemented agent (read-only) | `.agents/agents/code-reviewer.md` | Reviews code quality, security, performance, edge cases, and coding standards. |
| **Documentation Agent** | Skill-mapped (no standalone agent) | `.agents/skills/documentation/SKILL.md` inside `developer` / `code-reviewer` | Creates and updates technical documentation, ADRs, OKF knowledge docs, and runbooks. |

*(Security review and DevOps work follow the same pattern via `security-audit` and `devops` skills.)*

### Workflow Overview

For full feature work, tasks flow through these stages:

**Requirement → Planning → Architecture → Development → Testing → Code Review → Documentation**

```mermaid
flowchart TD
    R["Requirement (User Task)"] --> C["Task Router (ai-config/task-routing.yaml)"]
    C --> P["1. Planner (Implemented Agent)"]
    P --> A["2. Architect (Skill in Planner/Developer)"]
    A --> D["3. Developer (Implemented Agent)"]
    D --> Q["4. QA Engineer (Implemented Agent)"]
    Q --> CR["5. Code Reviewer (Implemented Agent, Read-Only)"]
    CR --> DOC["6. Documentation Agent (Skill in Developer/Reviewer)"]
    DOC --> G["Quality Gates & Execution Report (artifacts/reports/)"]
```

Not every agent runs for every task. [ai-config/task-routing.yaml](ai-config/task-routing.yaml) selects only what each task needs:

- `feature` / `refactoring`: `planner` → `developer` → `qa-engineer` → `code-reviewer`
- `bug_fix`: `developer` → `qa-engineer` → `code-reviewer` (skips `planner`)
- `code_review`: `code-reviewer` only
- `testing`: `qa-engineer` only
- `documentation`: `code-reviewer` (with `documentation` skill)
- `database`: `planner` → `developer` → `qa-engineer` (schema approval required)
- `devops`: `developer` → `qa-engineer` → `code-reviewer` (push/deploy approval required)

### Practical Feature Example

Suppose you ask: **"Add input validation to the report exporter."**

1. **Requirement**: You submit the request in chat or run `devnexus plan "Add input validation to report exporter"`. The router classifies it as `feature` and retrieves matching knowledge docs (`knowledge/`).
2. **Planning (`planner`)**: Reads the task and current exporter code, then breaks the work into ordered, testable steps (validation rules, error handling, tests, edge cases).
3. **Architecture (`architecture-design` skill)**: Confirms where validation belongs (inside `src/devnexus/report.py` rather than duplicated in scripts) and checks for any database or interface impact (none here).
4. **Development (`developer`)**: Adds the scoped validation logic in `src/devnexus/report.py` without changing unrelated files.
5. **Testing (`qa-engineer`)**: Adds and runs `pytest` cases for valid inputs, invalid inputs, and edge cases, reporting pass/fail evidence.
6. **Code Review (`code-reviewer`, read-only)**: Checks the diff for bugs, security risks, code quality, performance, and missing tests.
7. **Documentation (`documentation` skill)**: Updates relevant docs (for example, `knowledge/api/cli-contracts.md` or `README.md`) if behavior or flags changed, then records the run report under `artifacts/reports/`.

Before completion, DevNexusAI runs `python scripts/quality_gates.py` (or `devnexus gates`) to verify syntax, knowledge docs, config, tests, and secret scanning.

## Available CLI Commands

All working commands run from the repo root with `python` (see [knowledge/api/cli-contracts.md](knowledge/api/cli-contracts.md)):

| Command | Purpose |
| :--- | :--- |
| `python scripts/validate_okf.py [--root knowledge] [--strict] [--json]` | Validate OKF v0.3 knowledge docs (`--strict` fails on warnings). |
| `python scripts/retrieve_knowledge.py "<query>" [--domain D] [--limit N] [--json]` | Search ranked knowledge docs with status/freshness warnings. |
| `python scripts/orchestrate.py classify "<task>" [--json]` | Classify a task and show route scores. |
| `python scripts/orchestrate.py plan "<task>" [--task-id ID] [--write-report] [--json]` | Build a routing plan and optionally write `artifacts/reports/<task-id>.md`. |
| `python scripts/quality_gates.py [--json] [--out PATH]` | Run quality gates and save JSON results (default: `artifacts/test-results/quality-gates-latest.json`). |
| `python scripts/validate_config.py` | Validate YAML configs, `.agents/hooks.json`, agents, skills, and adapter manifests. |
| `python scripts/permission_guard.py [--format antigravity\|cline\|claude-code]` | Read `PreToolUse` JSON on stdin and output hook decision JSON on stdout (always exits `0`). |
| `python scripts/ide_sync.py detect [--json]` | Detect installed IDEs. |
| `python scripts/ide_sync.py matrix [--json]` | Print capability matrix across all 7 adapters. |
| `python scripts/ide_sync.py integrations [--json]` | Probe local integrations (Git, Git hosts, testing, MCP, CI/CD, Docker). |
| `python scripts/ide_sync.py sync --ide <id\|all> [--target DIR] [--dry-run] [--force] [--json]` | Generate native IDE config files from core files. |

### Installed `devnexus` CLI (Implemented in `0.1.0`, Not Yet on PyPI)

| Command | Purpose |
| :--- | :--- |
| `devnexus --version` | Show installed package version (`0.1.0`). |
| `devnexus init [--target DIR] [--dry-run] [--force] [--json]` | Copy bundled starter files into a project without overwriting existing files. |
| `devnexus setup [--ide <id\|all>] [--target DIR] [--dry-run] [--force] [--json]` | Generate native IDE config files (wires `devnexus guard` when repo `scripts/` is absent). |
| `devnexus doctor [--target DIR] [--strict] [--json]` | Check Python, config/OKF health, IDE detection, and local integrations. |
| `devnexus analyse [--target DIR] [--task "<text>"] [--json]` | Detect project stacks/manifests and optionally route a task. |
| `devnexus classify "<task>" [--target DIR] [--json]` | Classify a task. |
| `devnexus plan "<task>" [--target DIR] [--task-id ID] [--write-report] [--json]` | Build a routing plan and optionally write a report. |
| `devnexus retrieve "<query>" [--target DIR] [--domain D] [--limit N] [--json]` | Search OKF v0.3 knowledge docs. |
| `devnexus validate [--target DIR] [--strict] [--json]` | Validate OKF v0.3 knowledge docs. |
| `devnexus detect [--json]` / `devnexus matrix [--json]` / `devnexus integrations [--target DIR] [--json]` | Detect IDEs, print capability matrix, probe local integrations. |
| `devnexus gates [--target DIR] [--out PATH] [--json]` | Run quality gates (`--out` confined to target root). |
| `devnexus guard [--format antigravity\|cline\|claude-code] [--target DIR]` | Fail-closed `PreToolUse` hook handler (always exits `0`). |

## Example Developer Tasks

- **Build a feature**

  ```powershell
  python scripts/orchestrate.py plan "Add input validation to report exporter" --task-id FEAT-001 --write-report
  ```

  Routes to: `feature` → skills `requirement-analysis`, `architecture-design`, `backend-development`, `testing`, `code-review` → agents `planner`, `developer`, `qa-engineer`, `code-reviewer`.

- **Fix a bug**

  ```powershell
  python scripts/orchestrate.py plan "Fix wrong exit code on invalid config" --task-id BUG-001 --write-report
  ```

  Routes to: `bug_fix` → skills `debugging`, `backend-development`, `testing`, `code-review` → agents `developer`, `qa-engineer`, `code-reviewer`.

- **Review code**

  ```powershell
  python scripts/orchestrate.py plan "Review diff for security issues" --task-id REV-001 --write-report
  ```

  Routes to: `code_review` → skills `code-review`, `security-audit` → agent `code-reviewer` (read-only).

- **Generate tests**

  ```powershell
  python scripts/orchestrate.py plan "Add pytest regression tests for guard" --task-id TEST-001 --write-report
  ```

  Routes to: `testing` → skill `testing` → agent `qa-engineer`.

- **Update documentation**

  ```powershell
  python scripts/orchestrate.py plan "Update README and quick start docs" --task-id DOC-001 --write-report
  ```

  Routes to: `documentation` → skill `documentation` → agent `code-reviewer`.

## Security and Permission Guidelines

Rules live in [ai-config/permissions.yaml](ai-config/permissions.yaml) and are enforced by [src/devnexus/guard.py](src/devnexus/guard.py) via [scripts/permission_guard.py](scripts/permission_guard.py):

- **Automatic (`allow`)**: Read and edit workspace files, run local tests/lint/validation, create local branches.
- **Approval required (`ask`)**: Install packages or edit lockfiles, run shared DB schema migrations, `git push`, create/merge MRs, change CI secrets.
- **Denied (`deny`)**: Read secrets (`.env`, `.env.*`, `*.pem`, `*.key`, SSH keys, `credentials.json`, cloud configs), destructive deletes, `DROP DATABASE`/`DROP TABLE`, push to `main`/`master` or force push, production deploys.
- **Fail-closed guard**: Invalid JSON or unsupported `--format` returns `deny`.
- **MCP policy**: Never commit tokens. Configure Antigravity MCP globally at `~/.gemini/config/mcp_config.json` or in `.agents/plugins/<name>/mcp_config.json`.

For IDEs without native hooks (`cursor`, `vscode`, `windsurf`, `roo-code`), rely on manual approval prompts and run `python scripts/quality_gates.py` before committing.

## Repository Layout

- `AGENTS.md`, `GEMINI.md` — shared and Antigravity-specific rules
- `.agents/` — canonical `agents/`, `skills/`, and `hooks.json`
- `ai-config/` — `devnexus.yaml`, `task-routing.yaml`, `permissions.yaml`, `quality-gates.yaml`
- `adapters/` — 7 declarative IDE adapter manifests
- `core/`, `integrations/` — overview docs for vendor-neutral layers
- `docs/` — architecture, compatibility matrix, quick start, developer guide, IDE setup guides
- `knowledge/` — OKF v0.3 concept bundle (`index.md` + 8 domains)
- `specs/` — PRD, FRD, user stories, acceptance criteria
- `src/devnexus/` — core Python modules (`okf`, `router`, `guard`, `gates`, `report`, `adapters`, `integrations`)
- `scripts/` — CLI wrappers
- `tests/` — pytest unit, integration, and adapter tests
- `artifacts/` — assessments, plans, execution reports, and gate results
- `.claude/`, `.clinerules/`, `.cursor/`, `.github/`, `.roo/`, `.vscode/`, `.windsurf/`, `CLAUDE.md`, `.roomodes`, `.mcp.json` — generated IDE adapter configs

## Troubleshooting

- **New agents or hooks not picked up in Antigravity**: Reload the workspace or open a new session.
- **Hook allows a blocked command**: Run `pytest tests/test_guard.py` and confirm `.agents/hooks.json` calls `python ../scripts/permission_guard.py` (hook cwd is `.agents/`).
- **PowerShell syntax errors**: Windows PowerShell 5.1 does not support `&&` or `||`. Use `;` to separate commands.
- **Stale OKF warning**: Check the doc's `sources`, re-verify content, and update `verified` and `stale_after`.
- **Missing external CLIs (`glab`, `playwright`, `hercules`)**: Request approval before installing; record skip reasons in reports.
- **Cline hook on Windows**: `.clinerules/hooks/PreToolUse` is a POSIX `sh` script; use Git Bash or WSL if Cline runs hooks on Windows.
- **GitLab CI**: `.gitlab-ci.yml` is only validated locally as YAML; live execution is unverified (no remote configured).

## Contribution and Support

1. See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md), [CHANGELOG.md](CHANGELOG.md), and [LICENSE](LICENSE) (MIT).
2. Edit only canonical core files (`src/devnexus/`, `AGENTS.md`, `.agents/`, `ai-config/`, `adapters/`, `knowledge/`, `scripts/`, `tests/`).
3. Keep `src/devnexus/templates/` synced and regenerate IDE adapter files with `python scripts/ide_sync.py sync --ide all`.
4. Run `python scripts/validate_okf.py --strict`, `python scripts/validate_config.py`, and `python scripts/quality_gates.py`.
5. Leave `DevNexusAI_End_to_End_Implementation_Blueprint.docx` untouched.
6. Check [docs/developer-guide.md](docs/developer-guide.md), [knowledge/operations/runbook.md](knowledge/operations/runbook.md), and [artifacts/reports/ide-compatibility-status.md](artifacts/reports/ide-compatibility-status.md) for more details.

Report bugs, questions, or feature proposals via [GitHub Issues](https://github.com/aakashWebs/devnexusai/issues). Repository: [github.com/aakashWebs/devnexusai](https://github.com/aakashWebs/devnexusai).
