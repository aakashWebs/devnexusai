"""Tests for packaging metadata, bundled templates, devnexus CLI, and security fixes."""

from __future__ import annotations

import json
import re
import subprocess
import sys
import tomllib
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from devnexus import __version__  # noqa: E402
from devnexus.cli import main as cli_main  # noqa: E402
from devnexus.gates import scan_secrets  # noqa: E402
from devnexus.templates import bundled_template_dir, init_project  # noqa: E402


def test_pyproject_version_and_entrypoint() -> None:
    data = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert data["project"]["name"] == "devnexusai"
    assert data["project"]["version"] == __version__
    assert data["project"]["license"] == "MIT"
    assert data["project"]["scripts"]["devnexus"] == "devnexus.cli:main"
    assert (ROOT / "LICENSE").is_file()
    assert (ROOT / "src" / "devnexus" / "py.typed").is_file()


def test_bundled_templates_synced_and_clean() -> None:
    with bundled_template_dir() as tpl_root:
        for name in ("devnexus.yaml", "task-routing.yaml", "permissions.yaml"):
            assert (tpl_root / "ai-config" / name).read_text(encoding="utf-8") == (
                ROOT / "ai-config" / name
            ).read_text(encoding="utf-8")
        for rel_src, rel_tpl in (
            (".agents/agents", "agents"),
            (".agents/skills", "skills"),
            ("adapters", "adapters"),
        ):
            src_files = {p.relative_to(ROOT / rel_src).as_posix() for p in (ROOT / rel_src).rglob("*") if p.is_file()}
            tpl_files = {p.relative_to(tpl_root / rel_tpl).as_posix() for p in (tpl_root / rel_tpl).rglob("*") if p.is_file()}
            assert src_files == tpl_files

        pii_re = re.compile(r"(?i)([A-Za-z]:[\\/]+Users[\\/]+|/home/[^/\s]+|/Users/[^/\s]+|connected\s+as\s+)")
        for p in tpl_root.rglob("*"):
            if p.is_file():
                assert not pii_re.search(p.read_text(encoding="utf-8")), f"personal info in template: {p}"


def test_init_project_dry_run_and_no_overwrite(tmp_path: Path) -> None:
    custom = tmp_path / "AGENTS.md"
    custom.write_text("# Custom user rules\n", encoding="utf-8")

    dry = init_project(tmp_path, dry_run=True)
    assert "AGENTS.md" in dry["skipped"]
    assert ".agents/hooks.json" in dry["created"]
    assert not (tmp_path / ".agents").exists()

    res = init_project(tmp_path)
    assert ".agents/hooks.json" in res["created"]
    assert "AGENTS.md" in res["skipped"]
    assert custom.read_text(encoding="utf-8") == "# Custom user rules\n"
    hooks = json.loads((tmp_path / ".agents" / "hooks.json").read_text(encoding="utf-8"))
    assert hooks["devnexusai-permission-guard"]["PreToolUse"][0]["hooks"][0]["command"] == "devnexus guard"


def test_cli_end_to_end_in_clean_project(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    (tmp_path / "pyproject.toml").write_text('[project]\nname = "sample"\n', encoding="utf-8")
    (tmp_path / "tests").mkdir()

    assert cli_main(["init", "--target", str(tmp_path), "--json"]) == 0
    init_out = json.loads(capsys.readouterr().out)
    assert len(init_out["created"]) > 20

    assert cli_main(["setup", "--target", str(tmp_path), "--ide", "all", "--json"]) == 0
    setup_out = json.loads(capsys.readouterr().out)
    assert "claude-code" in setup_out["files"]
    cc_settings = json.loads((tmp_path / ".claude" / "settings.json").read_text(encoding="utf-8"))
    assert cc_settings["hooks"]["PreToolUse"][0]["hooks"][0]["command"] == "devnexus guard --format claude-code"
    cline_hook = (tmp_path / ".clinerules" / "hooks" / "PreToolUse").read_text(encoding="utf-8")
    assert "exec devnexus guard --format cline" in cline_hook

    assert cli_main(["doctor", "--target", str(tmp_path), "--strict", "--json"]) == 0
    doc_out = json.loads(capsys.readouterr().out)
    assert doc_out["ok"] is True
    assert doc_out["project"]["initialized"] is True

    assert cli_main(["analyse", "--target", str(tmp_path), "--task", "fix login bug", "--json"]) == 0
    an_out = json.loads(capsys.readouterr().out)
    assert "python" in an_out["stacks"]
    assert an_out["has_tests_dir"] is True
    assert an_out["task_plan"]["task_type"] == "bug_fix"

    assert cli_main(["plan", "add unit tests", "--target", str(tmp_path), "--task-id", "T-1", "--write-report", "--json"]) == 0
    plan_out = json.loads(capsys.readouterr().out)
    assert plan_out["task_type"] == "testing"
    assert (tmp_path / "artifacts" / "reports" / "T-1.md").is_file()

    assert cli_main(["validate", "--target", str(tmp_path), "--json"]) == 0
    assert cli_main(["retrieve", "overview", "--target", str(tmp_path), "--json"]) == 0
    assert cli_main(["detect", "--json"]) == 0
    assert cli_main(["matrix", "--json"]) == 0
    assert cli_main(["integrations", "--target", str(tmp_path), "--json"]) == 0


def test_cli_guard_fail_closed_and_formats(monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    import io

    monkeypatch.setattr(sys, "stdin", io.StringIO(json.dumps({"toolCall": {"name": "read_file", "args": {"Path": ".env"}}})))
    assert cli_main(["guard"]) == 0
    assert json.loads(capsys.readouterr().out)["decision"] == "deny"

    monkeypatch.setattr(sys, "stdin", io.StringIO("{bad-json"))
    assert cli_main(["guard"]) == 0
    assert json.loads(capsys.readouterr().out)["decision"] == "deny"

    assert cli_main(["guard", "--format", "bogus"]) == 0
    assert json.loads(capsys.readouterr().out)["decision"] == "deny"


def test_quality_gates_rejects_path_traversal(tmp_path: Path) -> None:
    proc = subprocess.run(
        [sys.executable, "scripts/quality_gates.py", "--out", "../../outside.json"],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode != 0
    assert "escapes root boundary" in proc.stderr

    assert cli_main(["gates", "--target", str(tmp_path), "--out", "../escape.json"]) == 1


def test_secret_scan_skips_build_artifacts_and_scans_mdc(tmp_path: Path) -> None:
    fake = "glpat-" + "Z" * 24
    for skip_dir in ("build", "dist", "devnexusai.egg-info"):
        d = tmp_path / skip_dir
        d.mkdir()
        (d / "ignored.py").write_text(f"token = '{fake}'\n", encoding="utf-8")
    assert scan_secrets(tmp_path)["status"] == "pass"

    (tmp_path / "rule.mdc").write_text(f"token: {fake}\n", encoding="utf-8")
    res = scan_secrets(tmp_path)
    assert res["status"] == "fail"
    assert any("rule.mdc" in f for f in res["findings"])
