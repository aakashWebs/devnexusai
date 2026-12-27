# Contributing to DevNexusAI

1. Edit canonical source files only (`src/devnexus/`, `AGENTS.md`, `.agents/`, `ai-config/`, `adapters/`, `knowledge/`, `scripts/`, `tests/`).
2. Keep `src/devnexus/templates/` synced when changing `ai-config/{devnexus,task-routing,permissions}.yaml`, `adapters/`, `.agents/agents/`, or `.agents/skills/`.
3. Regenerate native IDE configs with `python scripts/ide_sync.py sync --ide all` (or `devnexus setup`).
4. Do not commit secrets, tokens, `.env` files, personal paths, or generated `dist/`/`build/` artifacts.
5. Leave `DevNexusAI_End_to_End_Implementation_Blueprint.docx` untouched.
6. Run before submitting changes:

```bash
python scripts/validate_okf.py --strict
python scripts/validate_config.py
python scripts/quality_gates.py
pytest -q
```

Use [LICENSE](LICENSE) (MIT) terms for all contributions.
