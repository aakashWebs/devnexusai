"""Vendor-neutral integration interfaces and non-destructive local probes."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path
from typing import Any, Protocol


class IntegrationProbe(Protocol):
    name: str

    def probe(self, repo_root: Path) -> dict[str, Any]: ...


def _run_probe(cmd: list[str], cwd: Path, timeout: int = 8) -> tuple[bool, str]:
    try:
        proc = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=timeout, check=False)
    except (OSError, subprocess.SubprocessError) as exc:
        return False, str(exc)
    out = (proc.stdout + proc.stderr).strip().splitlines()
    return proc.returncode == 0, (out[0] if out else "")


class GitIntegration:
    name = "git"

    def probe(self, repo_root: Path) -> dict[str, Any]:
        if not shutil.which("git"):
            return {"name": self.name, "status": "unavailable", "detail": "git CLI missing"}
        ok, ver = _run_probe(["git", "--version"], repo_root)
        ok_b, branch = _run_probe(["git", "branch", "--show-current"], repo_root)
        b_label = branch if (ok_b and branch) else "detached"
        return {
            "name": self.name,
            "status": "verified" if ok else "error",
            "detail": f"{ver}; branch={b_label}",
        }


class GitHostIntegration:
    name = "git_hosts"

    def probe(self, repo_root: Path) -> dict[str, Any]:
        hosts: dict[str, str] = {}
        gh = shutil.which("gh")
        if gh:
            ok, login = _run_probe(["gh", "api", "user", "--jq", ".login"], repo_root)
            hosts["github"] = f"verified ({login})" if ok else "cli_present_unauth"
        else:
            hosts["github"] = "unavailable (gh missing on Python PATH)"
        hosts["gitlab"] = "cli_present" if shutil.which("glab") else "unavailable (glab missing)"
        if any(v.startswith("verified") for v in hosts.values()):
            status = "partial"
        elif any("cli_present" in v for v in hosts.values()):
            status = "cli_present"
        else:
            status = "unavailable"
        return {"name": self.name, "status": status, "hosts": hosts}


class TestingIntegration:
    name = "testing"

    def probe(self, repo_root: Path) -> dict[str, Any]:
        tools = {
            "pytest": "available" if shutil.which("pytest") else "unavailable",
            "playwright": "available" if shutil.which("playwright") else "unavailable (use IDE browser fallback)",
            "hercules": "available" if shutil.which("hercules") else "unavailable (use pytest FRD fallback)",
        }
        return {"name": self.name, "status": "partial" if tools["pytest"] == "available" else "unavailable", "tools": tools}


class FilesystemIntegration:
    name = "filesystem"

    def probe(self, repo_root: Path) -> dict[str, Any]:
        return {
            "name": self.name,
            "status": "verified" if repo_root.exists() and repo_root.is_dir() else "error",
            "detail": f"workspace={repo_root.as_posix()}",
        }


class CICDIntegration:
    name = "cicd"

    def probe(self, repo_root: Path) -> dict[str, Any]:
        tpl = repo_root / ".gitlab-ci.yml"
        return {
            "name": self.name,
            "status": "local_template_only" if tpl.exists() else "missing",
            "detail": ".gitlab-ci.yml present (remote run unverified)" if tpl.exists() else "no CI template",
        }


class DockerIntegration:
    name = "docker"

    def probe(self, repo_root: Path) -> dict[str, Any]:
        exe = shutil.which("docker")
        return {
            "name": self.name,
            "status": "binary_present_unprobed" if exe else "unavailable",
            "detail": exe or "docker CLI missing",
        }


class MCPIntegration:
    name = "mcp"

    def probe(self, repo_root: Path) -> dict[str, Any]:
        active: list[str] = []
        stubs: list[str] = []
        for rel in (".cursor/mcp.json", ".vscode/mcp.json", ".mcp.json", ".roo/mcp.json"):
            p = repo_root / rel
            if not p.exists():
                continue
            try:
                data = json.loads(p.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                stubs.append(rel)
                continue
            servers = data.get("mcpServers") or data.get("servers") or {}
            real = [k for k, v in servers.items() if k != "_devnexusai_note" and not (isinstance(v, dict) and v.get("disabled"))]
            if real:
                active.append(rel)
            else:
                stubs.append(rel)
        if active:
            return {"name": self.name, "status": "configured", "detail": f"active={active}; stubs={stubs}"}
        return {"name": self.name, "status": "ide_managed", "detail": f"no active project servers (stubs={stubs})"}


def probe_all_integrations(repo_root: Path) -> list[dict[str, Any]]:
    probes: list[IntegrationProbe] = [
        MCPIntegration(),
        GitIntegration(),
        GitHostIntegration(),
        TestingIntegration(),
        FilesystemIntegration(),
        CICDIntegration(),
        DockerIntegration(),
    ]
    return [p.probe(repo_root) for p in probes]
