"""Quality gate runner with built-in secret scan and diff hygiene."""

from __future__ import annotations

import re
import subprocess
from pathlib import Path
from typing import Any

import yaml

from devnexus.guard import DEFAULT_SECRET_PATHS
from devnexus.report import SECRET_PATTERNS, redact_secrets

SKIP_SCAN_DIRS = {".git", "__pycache__", ".pytest_cache", ".venv", "node_modules", "build", "dist"}
TEXT_SUFFIXES = {
    ".md", ".mdc", ".py", ".yaml", ".yml", ".json", ".txt", ".sh", ".ps1", ".toml", ".ini",
    ".js", ".ts", ".sql", ".tf", ".conf", ".cfg", ".xml", ".log", ".env",
}
EXTENSIONLESS_SCAN = {"dockerfile", "id_rsa", "id_ed25519", "id_ecdsa", "id_dsa", "credentials"}
MAX_SCAN_BYTES = 2_000_000


def scan_secrets(repo_root: Path) -> dict[str, Any]:
    findings: list[str] = []
    for path in sorted(repo_root.rglob("*")):
        if not path.is_file():
            continue
        if any(part in SKIP_SCAN_DIRS or part.endswith(".egg-info") for part in path.parts):
            continue
        rel = path.relative_to(repo_root).as_posix()
        if any(re.search(pat, rel, flags=re.IGNORECASE) for pat in DEFAULT_SECRET_PATHS):
            findings.append(f"{rel}: sensitive filename committed")
            continue
        if path.suffix.lower() not in TEXT_SUFFIXES and path.name.lower() not in EXTENSIONLESS_SCAN:
            continue
        try:
            if path.stat().st_size > MAX_SCAN_BYTES:
                continue
            content = path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        for label, regex in SECRET_PATTERNS:
            if regex.search(content):
                findings.append(f"{rel}: matched {label}")
    return {
        "status": "pass" if not findings else "fail",
        "findings": findings,
    }


def check_diff_hygiene(repo_root: Path) -> dict[str, Any]:
    try:
        proc = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=repo_root,
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return {"status": "skip", "reason": str(exc)}
    if proc.returncode != 0:
        return {"status": "skip", "reason": proc.stderr.strip() or "git status failed"}
    lines = [line for line in proc.stdout.splitlines() if line.strip()]
    return {"status": "pass", "changed_entries": len(lines)}


_USER_PATH_RE = re.compile(r"([A-Za-z]:\\{1,2}Users\\{1,2}|[A-Za-z]:/Users/|/Users/|/home/)[^\\/\s\"']+")


def _scrub_output(text: str) -> str:
    return _USER_PATH_RE.sub(r"\1<user>", redact_secrets(text))


def run_gates(repo_root: Path, config_path: Path | None = None) -> dict[str, Any]:
    config_path = config_path or (repo_root / "ai-config" / "quality-gates.yaml")
    try:
        cfg = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except (OSError, yaml.YAMLError) as exc:
        return {"ok": False, "passed": 0, "failed": 1, "skipped": 0, "results": [{"id": "config-load", "required": True, "status": "fail", "output": str(exc)}]}
    if not isinstance(cfg, dict) or not isinstance(cfg.get("gates"), list):
        return {"ok": False, "passed": 0, "failed": 1, "skipped": 0, "results": [{"id": "config-load", "required": True, "status": "fail", "output": "quality-gates.yaml must define a 'gates' list"}]}

    results: list[dict[str, Any]] = []
    required_failed = False

    for gate in cfg["gates"]:
        gid = gate.get("id", "unnamed-gate")
        required = bool(gate.get("required", False))
        if gate.get("skip_reason"):
            results.append({"id": gid, "required": required, "status": "skip", "reason": gate["skip_reason"]})
            continue
        builtin = gate.get("builtin")
        if builtin == "secret_scan":
            res = scan_secrets(repo_root)
            results.append({"id": gid, "required": required, **res})
        elif builtin == "diff_hygiene":
            res = check_diff_hygiene(repo_root)
            results.append({"id": gid, "required": required, **res})
        else:
            cmd = gate.get("command")
            if not isinstance(cmd, list) or not cmd:
                results.append({"id": gid, "required": required, "status": "fail", "output": "missing command list"})
            else:
                try:
                    proc = subprocess.run(
                        cmd,
                        cwd=repo_root,
                        capture_output=True,
                        text=True,
                        timeout=120,
                        check=False,
                    )
                    ok = proc.returncode == 0
                    raw_out = (proc.stdout + proc.stderr).strip()
                    results.append(
                        {
                            "id": gid,
                            "required": required,
                            "status": "pass" if ok else "fail",
                            "returncode": proc.returncode,
                            "output": _scrub_output(raw_out[-1000:]),
                        }
                    )
                except (OSError, subprocess.SubprocessError) as exc:
                    results.append({"id": gid, "required": required, "status": "fail", "output": _scrub_output(str(exc))})
        if required and results[-1]["status"] in {"fail", "skip"}:
            required_failed = True

    return {
        "ok": not required_failed,
        "passed": sum(1 for r in results if r["status"] == "pass"),
        "failed": sum(1 for r in results if r["status"] == "fail"),
        "skipped": sum(1 for r in results if r["status"] == "skip"),
        "results": results,
    }
