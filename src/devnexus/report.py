"""Secret-redacted execution report generator and shared secret patterns."""

from __future__ import annotations

import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

WINDOWS_RESERVED = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)), *(f"LPT{i}" for i in range(1, 10))}

SECRET_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("aws-access-key", re.compile(r"\b(?:AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("google-api-key", re.compile(r"\bAIza[0-9A-Za-z\-_]{35}\b")),
    ("github-token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{36,}\b")),
    ("gitlab-token", re.compile(r"\bglpat-[A-Za-z0-9\-_]{20,}\b")),
    ("openai-like-key", re.compile(r"\bsk-[A-Za-z0-9]{20,}\b")),
    ("slack-token", re.compile(r"\bxox[baprs]-[A-Za-z0-9\-]{10,}\b")),
    ("bearer-token", re.compile(r"(?i)\bBearer\s+[A-Za-z0-9\-._~+/]+=*")),
    ("db-uri-credentials", re.compile(r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^:\s/@]+:[^@\s/]+@")),
    (
        "private-key-block",
        re.compile(
            r"-----BEGIN (?:RSA |EC |DSA |OPENSSH |ENCRYPTED |PGP )?PRIVATE KEY-----"
            r"(?:[\s\S]*?-----END (?:RSA |EC |DSA |OPENSSH |ENCRYPTED |PGP )?PRIVATE KEY-----)?",
        ),
    ),
]

KV_SECRET_RE = re.compile(
    r"(?i)([\"']?(?:token|password|secret|api[_-]?key|aws_secret_access_key)[\"']?\s*[:=]\s*)"
    r"(\"[^\"]*\"|'[^']*'|[^\s,;]+)"
)


def redact_secrets(text: str) -> str:
    out = text
    for _, pat in SECRET_PATTERNS:
        out = pat.sub("[REDACTED]", out)
    out = KV_SECRET_RE.sub(lambda m: f"{m.group(1)}[REDACTED]", out)
    return out


def _sanitize_task_id(task_id: str) -> str:
    safe = re.sub(r"[^A-Za-z0-9_.-]+", "-", task_id).strip(" ._-") or "task-report"
    if safe.upper().split(".", 1)[0] in WINDOWS_RESERVED:
        safe = f"task-{safe}"
    return safe


def render_execution_report(
    task_id: str,
    plan: dict[str, Any],
    files_changed: list[str] | None = None,
    checks: list[dict[str, Any]] | None = None,
    tools_used: list[str] | None = None,
    notes: str = "",
) -> str:
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    clean_id = re.sub(r"[\r\n]+", " ", str(task_id)).strip()
    k_items: list[str] = []
    for k in plan.get("knowledge") or []:
        k_items.append(f"- `{k['path']}` (status={k['status']}, score={k['score']})")
        for w in k.get("warnings") or []:
            k_items.append(f"  - WARN: {w}")
        if k.get("conflict_note"):
            k_items.append(f"  - CONFLICT: {k['conflict_note']}")
    knowledge_lines = "\n".join(k_items) or "- None retrieved"
    skills = ", ".join(f"`{s}`" for s in plan.get("skills", [])) or "None"
    agents = ", ".join(f"`{a}`" for a in plan.get("agents", [])) or "None"
    approvals = ", ".join(f"`{a}`" for a in plan.get("approvals", [])) or "None"
    changed_lines = "\n".join(f"- `{f}`" for f in (files_changed or [])) or "- None yet (planning stage)"
    tools_line = ", ".join(f"`{t}`" for t in (tools_used or [])) or "None"
    if checks:
        check_lines = "\n".join(
            f"- `{c['id']}`: **{c['status']}**" + (f" ({c['reason']})" if c.get("reason") else "")
            for c in checks
        )
    else:
        check_lines = "- Not yet executed"

    body = f"""# Execution Report: {clean_id}

- **Generated**: {ts}
- **Task**: {plan.get("task", "")}
- **Classification**: `{plan.get("task_type", "unknown")}` (scores={plan.get("scores", {})})
- **Approvals required**: {approvals}

## Knowledge Retrieved
{knowledge_lines}

## Skills and Agents Selected
- **Skills**: {skills}
- **Agents**: {agents}

## Tools Invoked
- {tools_line}

## Files Changed
{changed_lines}

## Quality Gates / Checks
{check_lines}

## Notes and Limitations
{notes or "None."}
"""
    return redact_secrets(body)


def write_execution_report(repo_root: Path, task_id: str, content: str) -> Path:
    safe_id = _sanitize_task_id(task_id)
    out_dir = repo_root / "artifacts" / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / f"{safe_id}.md"
    out_path.write_text(redact_secrets(content), encoding="utf-8")
    return out_path
