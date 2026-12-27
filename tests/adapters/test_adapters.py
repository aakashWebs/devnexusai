"""Tests for IDE adapter manifests, detection, capability matrix, and config generation."""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from devnexus.adapters import (  # noqa: E402
    VALID_CAP_STATUSES,
    capability_matrix,
    detect_ide,
    format_hook_decision,
    load_devnexus_config,
    load_manifests,
    normalize_hook_payload,
    render_adapter_files,
    sync_adapter,
)

EXPECTED_IDES = ["antigravity", "cursor", "vscode", "claude-code", "windsurf", "cline", "roo-code"]


def test_all_seven_adapters_registered_and_valid() -> None:
    cfg = load_devnexus_config(ROOT)
    manifests = load_manifests(ROOT)
    assert list(manifests.keys()) == EXPECTED_IDES
    req_caps = cfg["required_capabilities"]
    for ide_id, m in manifests.items():
        for cap in req_caps:
            assert m["capabilities"][cap] in VALID_CAP_STATUSES, f"{ide_id}:{cap}"


def test_detect_and_capability_matrix() -> None:
    rows = capability_matrix(ROOT)
    by_id = {r["id"]: r for r in rows}
    assert set(by_id.keys()) == set(EXPECTED_IDES)
    assert by_id["antigravity"]["runtime_status"] in {"verified_active", "not_detected"}
    # Non-Antigravity IDEs must never falsely claim verified runtime.
    for ide_id in EXPECTED_IDES[1:]:
        assert by_id[ide_id]["runtime_status"] in {"detected_unverified", "not_detected"}
    det_ag = detect_ide({"id": "antigravity", "name": "Antigravity", "detection": {"cli": ["python"]}})
    assert det_ag["runtime_status"] == "verified_active"
    det_other = detect_ide({"id": "cursor", "name": "Cursor", "detection": {"cli": ["python"]}})
    assert det_other["runtime_status"] == "detected_unverified"
    det = detect_ide({"id": "fake", "name": "Fake", "detection": {"cli": ["definitely_missing_ide_xyz"]}})
    assert det["detected"] is False
    assert det["runtime_status"] == "not_detected"


def test_sync_generates_native_configs_and_preserves_unrelated_files(tmp_path: Path) -> None:
    unrelated = tmp_path / "keep.txt"
    unrelated.write_text("developer work", encoding="utf-8")

    # Antigravity leaves canonical workspace untouched.
    assert sync_adapter("antigravity", ROOT, tmp_path) == []

    for ide_id in EXPECTED_IDES[1:]:
        written = sync_adapter(ide_id, ROOT, tmp_path)
        assert written, f"{ide_id} should generate files"
        for rel in written:
            p = tmp_path / rel
            assert p.exists()
            text = p.read_text(encoding="utf-8")
            assert text.strip()
            if p.suffix == ".json":
                json.loads(text)
    assert unrelated.read_text(encoding="utf-8") == "developer work"


def test_cross_ide_consistency_agents_skills_mcp_and_fallbacks(tmp_path: Path) -> None:
    # Shared core rules appear across every generated IDE rule file.
    rule_files = {
        "cursor": ".cursor/rules/devnexusai.mdc",
        "vscode": ".github/copilot-instructions.md",
        "claude-code": "CLAUDE.md",
        "windsurf": ".windsurf/rules/devnexusai.md",
        "cline": ".clinerules/devnexusai.md",
        "roo-code": ".roo/rules/devnexusai.md",
    }
    for ide_id, rel in rule_files.items():
        files = render_adapter_files(ide_id, ROOT)
        assert rel in files
        assert "DevNexusAI" in files[rel]
        assert "quality_gates.py" in files[rel]

    # Roo Code .roomodes parses cleanly as YAML with all 4 core agents.
    roo_modes = yaml.safe_load(render_adapter_files("roo-code", ROOT)[".roomodes"])
    slugs = [m["slug"] for m in roo_modes["customModes"]]
    assert slugs == ["devnexus-code-reviewer", "devnexus-developer", "devnexus-planner", "devnexus-qa-engineer"]

    # VS Code & Claude Code map all 4 agents and 12 skills natively.
    vs_files = render_adapter_files("vscode", ROOT)
    assert len([k for k in vs_files if k.startswith(".github/agents/")]) == 4
    assert len([k for k in vs_files if k.startswith(".github/skills/")]) == 12
    cc_files = render_adapter_files("claude-code", ROOT)
    assert len([k for k in cc_files if k.startswith(".claude/agents/")]) == 4
    assert len([k for k in cc_files if k.startswith(".claude/skills/")]) == 12

    # Dry run does not write files.
    out = sync_adapter("cursor", ROOT, tmp_path, dry_run=True)
    assert out
    assert not (tmp_path / ".cursor").exists()


@pytest.mark.parametrize(
    "fmt,payload,expected_key,expected_val",
    [
        ("antigravity", {"toolCall": {"name": "read_file", "args": {"Path": ".env"}}}, "decision", "deny"),
        ("claude-code", {"tool_name": "Read", "tool_input": {"file_path": ".env"}}, "hookSpecificOutput", "deny"),
        ("claude-code", {"tool_name": "Bash", "tool_input": {"command": "git push origin main"}}, "hookSpecificOutput", "deny"),
        ("cline", {"preToolUse": {"toolName": "read_file", "parameters": {"path": ".env"}}}, "cancel", True),
        ("cline", {"preToolUse": {"toolName": "execute_command", "parameters": {"command": "pip install foo"}}}, "cancel", True),
    ],
)
def test_hook_format_normalization_and_cli(fmt: str, payload: dict, expected_key: str, expected_val: object) -> None:
    proc = subprocess.run(
        [sys.executable, "scripts/permission_guard.py", "--format", fmt],
        cwd=ROOT,
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    data = json.loads(proc.stdout)
    if expected_key == "hookSpecificOutput":
        assert data["hookSpecificOutput"]["permissionDecision"] == expected_val
    else:
        assert data[expected_key] == expected_val


def test_hook_invalid_format_exits_zero_and_denies() -> None:
    proc = subprocess.run(
        [sys.executable, "scripts/permission_guard.py", "--format", "bogus"],
        cwd=ROOT,
        input="{}",
        capture_output=True,
        text=True,
        check=False,
    )
    assert proc.returncode == 0
    assert json.loads(proc.stdout)["decision"] == "deny"


def test_overwrite_guard_and_exported_least_privilege(tmp_path: Path) -> None:
    custom = tmp_path / "CLAUDE.md"
    custom.write_text("# My custom user notes\n", encoding="utf-8")
    sync_adapter("claude-code", ROOT, tmp_path)
    assert custom.read_text(encoding="utf-8") == "# My custom user notes\n"

    cc_files = render_adapter_files("claude-code", ROOT)
    assert "tools: Read, Bash" in cc_files[".claude/agents/code-reviewer.md"]
    assert "Write" not in cc_files[".claude/agents/code-reviewer.md"].split("---", 2)[1]
    assert "Edit" not in cc_files[".claude/agents/code-reviewer.md"].split("---", 2)[1]

    vs_files = render_adapter_files("vscode", ROOT)
    assert 'tools: ["read", "runCommands"]' in vs_files[".github/agents/code-reviewer.agent.md"]
