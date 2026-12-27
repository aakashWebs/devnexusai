# Security Policy

## Reporting a Vulnerability

Do not open public issues for security vulnerabilities or post secrets, tokens, or personal data. Report vulnerabilities privately via [GitHub Security Advisories](https://github.com/aakashWebs/devnexusai/security/advisories/new).

## Security Model

- `ai-config/permissions.yaml` and `devnexus guard` enforce `allow`, `ask`, and `deny` guardrails for `PreToolUse` hooks.
- Regex-based command blocking is defense-in-depth, not an OS sandbox. Run untrusted repositories in isolated environments.
- `devnexus gates` runs configured commands from `ai-config/quality-gates.yaml` with `shell=False` and enforces workspace containment on `--out`. Review `quality-gates.yaml` before running gates on an untrusted project.
- Releases use GitHub Actions OIDC Trusted Publishing rather than permanent PyPI API tokens.
