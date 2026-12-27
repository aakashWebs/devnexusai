# DevNexusAI Developer Guide

## Standard Workflows (Same Core Across All IDEs)
1. **Implement feature / Fix bug / Review / Tests / Docs / Performance / Git prep**:
   - Classify & plan: `python scripts/orchestrate.py plan "<task>" --task-id ID --write-report`
   - Retrieve context: `python scripts/retrieve_knowledge.py "<query>"`
   - Validate OKF: `python scripts/validate_okf.py --strict`
   - Run gates: `python scripts/quality_gates.py`
   - Run tests: `pytest -q`

## IDE Commands
- Detect installed IDEs: `python scripts/ide_sync.py detect`
- Capability matrix: `python scripts/ide_sync.py matrix`
- Integration probes: `python scripts/ide_sync.py integrations`
- Preview generated files: `python scripts/ide_sync.py sync --ide all --dry-run`
- Sync one or all IDEs: `python scripts/ide_sync.py sync --ide <id|all>`

## Security Rules
- Never commit secrets or modify global IDE configs automatically.
- Approvals required for dependency installs, DB migrations, remote pushes/MRs, and prod deploys.
- Prohibited: secret reads (`.env`, `.pem`, `.key`), force push / push to `main`, `DROP TABLE`, prod deploys.
