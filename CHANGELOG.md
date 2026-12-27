# Changelog

All notable changes to DevNexusAI follow Semantic Versioning.

## [0.1.0] — Unreleased

### Added
- PEP 621 `pyproject.toml`, MIT `LICENSE`, `py.typed`, and `devnexusai` package metadata.
- Self-contained `devnexus` CLI (`init`, `setup`, `doctor`, `analyse`, `classify`, `plan`, `retrieve`, `validate`, `detect`, `matrix`, `integrations`, `gates`, `guard`).
- Bundled starter templates under `src/devnexus/templates/` loaded via `importlib.resources` (zero PII).
- `use_cli_guard` mode for adapter-generated Claude Code and Cline hooks (`devnexus guard`).
- GitHub Actions CI (`.github/workflows/ci.yml`) and PyPI Trusted Publishing (`.github/workflows/publish.yml`).
- `CONTRIBUTING.md`, `SECURITY.md`, `CHANGELOG.md`, and `.gitattributes`.
- `tests/test_packaging.py` covering packaging metadata, template sync, isolated CLI flow, guard fail-closed behavior, and security regressions.

### Security
- Enforced `_ensure_within()` containment on `--out` in `scripts/quality_gates.py` and `devnexus gates`.
- Added `build/`, `dist/`, and `*.egg-info` skips plus `.mdc` scanning in `scan_secrets()`.
- Scrubbed local Windows user paths and GitHub handle from repo docs and artifacts; added output user-path scrubbing in `devnexus.gates`.
