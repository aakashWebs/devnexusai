"""Tests for PreToolUse permission guard hook and secret scanning."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from devnexus.gates import scan_secrets  # noqa: E402
from devnexus.guard import evaluate_tool_call, load_policy  # noqa: E402


def _policy() -> dict:
    return load_policy(ROOT / "ai-config" / "permissions.yaml")


def test_allows_workspace_read_and_tests() -> None:
    pol = _policy()
    assert evaluate_tool_call({"toolCall": {"name": "read_file", "args": {"Path": "src/devnexus/okf.py"}}}, pol)["decision"] == "allow"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "pytest -q"}}}, pol)["decision"] == "allow"


def test_denies_secrets_force_push_drop_and_prod_deploy() -> None:
    pol = _policy()
    assert evaluate_tool_call({"toolCall": {"name": "read_file", "args": {"Path": "C:/repo/.env"}}}, pol)["decision"] == "deny"
    assert evaluate_tool_call({"toolCall": {"name": "read_file", "args": {"Path": "keys/id_rsa"}}}, pol)["decision"] == "deny"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "git push origin main"}}}, pol)["decision"] == "deny"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "git push --force origin feat"}}}, pol)["decision"] == "deny"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "DROP TABLE users;"}}}, pol)["decision"] == "deny"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "kubectl apply -f app.yml --namespace prod"}}}, pol)["decision"] == "deny"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "Get-Content .env"}}}, pol)["decision"] == "deny"


def test_asks_for_installs_push_and_migrations() -> None:
    pol = _policy()
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "pip install requests"}}}, pol)["decision"] == "ask"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "pnpm add zod"}}}, pol)["decision"] == "ask"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "git push origin feat/x"}}}, pol)["decision"] == "ask"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "alembic upgrade head"}}}, pol)["decision"] == "ask"


def test_hook_script_cli_exit_zero_and_valid_json() -> None:
    payload = json.dumps({"toolCall": {"name": "run_command", "args": {"CommandLine": "git push origin main"}}})
    proc = subprocess.run(
        [sys.executable, "../scripts/permission_guard.py"],
        cwd=ROOT / ".agents",
        input=payload,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    data = json.loads(proc.stdout)
    assert data["decision"] == "deny"


def test_secret_scan_detects_token(tmp_path: Path) -> None:
    fake = "glpat-" + "Z" * 24
    (tmp_path / "leak.md").write_text(f"token: {fake}\n", encoding="utf-8")
    res = scan_secrets(tmp_path)
    assert res["status"] == "fail"
    assert len(res["findings"]) == 1


def test_secret_scan_flags_sensitive_filename(tmp_path: Path) -> None:
    (tmp_path / ".env").write_text("DEBUG=1\n", encoding="utf-8")
    res = scan_secrets(tmp_path)
    assert res["status"] == "fail"
    assert any("sensitive filename" in f for f in res["findings"])


def test_guard_blocks_bypasses_and_ntfs_ads() -> None:
    pol = _policy()
    assert evaluate_tool_call({"toolCall": {"name": "read_file", "args": {"AbsolutePath": "secret.pem::$DATA"}}}, pol)["decision"] == "deny"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "git -C repo push origin +HEAD:main"}}}, pol)["decision"] == "deny"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "git push -uf origin feat"}}}, pol)["decision"] == "deny"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "Remove-Item -Recurse -Force foo"}}}, pol)["decision"] == "deny"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "python -m pip install foo"}}}, pol)["decision"] == "ask"
    assert evaluate_tool_call({"toolCall": {"name": "run_command", "args": {"CommandLine": "uv add httpx"}}}, pol)["decision"] == "ask"


def test_guard_fails_closed_on_invalid_json() -> None:
    proc = subprocess.run(
        [sys.executable, "../scripts/permission_guard.py"],
        cwd=ROOT / ".agents",
        input="{not-json",
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    assert json.loads(proc.stdout)["decision"] == "deny"
