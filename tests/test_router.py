"""Tests for deterministic task routing and execution report redaction."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from devnexus.report import redact_secrets, render_execution_report, write_execution_report  # noqa: E402
from devnexus.router import build_plan, classify_task, load_routing  # noqa: E402


@pytest.mark.parametrize(
    "task,expected",
    [
        ("Add new export feature for reports", "feature"),
        ("Fix crash bug in OKF parser", "bug_fix"),
        ("Refactor router module to simplify ties", "refactoring"),
        ("Run security review on diff", "code_review"),
        ("Write pytest regression tests", "testing"),
        ("Update README documentation and runbook", "documentation"),
        ("Create database schema migration for users", "database"),
        ("Update GitLab CI pipeline and docker config", "devops"),
    ],
)
def test_classify_all_eight_routes(task: str, expected: str) -> None:
    cfg = load_routing(ROOT / "ai-config" / "task-routing.yaml")
    task_type, _ = classify_task(task, cfg)
    assert task_type == expected


def test_build_plan_selects_minimal_agents_and_knowledge() -> None:
    plan = build_plan("Fix bug in CLI contract", ROOT)
    assert plan["task_type"] == "bug_fix"
    assert "planner" not in plan["agents"]
    assert "debugging" in plan["skills"]
    assert plan["knowledge"]


def test_report_redacts_secrets(tmp_path: Path) -> None:
    # Build fake tokens dynamically so secret_scan does not flag this test file.
    fake_aws = "AKIA" + "1234567890ABCDEF"
    fake_pat = "glpat-" + "a" * 24
    raw = f"password=supersecret token: abc {fake_aws} {fake_pat}"
    redacted = redact_secrets(raw)
    assert "supersecret" not in redacted
    assert fake_aws not in redacted
    assert fake_pat not in redacted

    plan = build_plan("Add feature", ROOT)
    plan["task"] = f"demo password=topsecret {fake_aws}"
    md = render_execution_report("TEST-1", plan)
    out = write_execution_report(tmp_path, "TEST/1", md)
    assert out.exists()
    content = out.read_text(encoding="utf-8")
    assert "topsecret" not in content
    assert fake_aws not in content


def test_report_redacts_quoted_json_pem_and_windows_reserved(tmp_path: Path) -> None:
    # Assemble markers dynamically to avoid tripping repo secret_scan.
    pem_hdr = "-----BEGIN " + "PRIVATE KEY-----"
    pem_end = "-----END " + "PRIVATE KEY-----"
    raw = f'{{"api_key": "my secret val"}} {pem_hdr}\nabc\n{pem_end}'
    out_txt = redact_secrets(raw)
    assert "my secret val" not in out_txt
    assert pem_hdr not in out_txt
    assert "abc" not in out_txt

    reserved = write_execution_report(tmp_path, "CON", "ok")
    assert reserved.name == "task-CON.md"


def test_report_renders_okf_warnings_and_conflicts() -> None:
    plan = {
        "task": "demo task",
        "task_type": "feature",
        "scores": {"feature": 1},
        "skills": ["backend-development"],
        "agents": ["developer"],
        "approvals": [],
        "knowledge": [
            {
                "path": "knowledge/a.md",
                "status": "draft",
                "score": 2.5,
                "warnings": ["doc is draft"],
                "conflict_note": "conflicts with knowledge/b.md",
            },
            {"path": "knowledge/clean.md", "status": "stable", "score": 1.0},
        ],
    }
    md = render_execution_report("TASK-WARN-1", plan)
    lines = md.splitlines()
    a_idx = lines.index("- `knowledge/a.md` (status=draft, score=2.5)")
    assert lines[a_idx + 1] == "  - WARN: doc is draft"
    assert lines[a_idx + 2] == "  - CONFLICT: conflicts with knowledge/b.md"
    assert md.count("  - WARN:") == 1
    assert md.count("  - CONFLICT:") == 1
    clean_idx = lines.index("- `knowledge/clean.md` (status=stable, score=1.0)")
    assert lines[clean_idx + 1] == ""

    empty_md = render_execution_report("TASK-EMPTY-1", {**plan, "knowledge": []})
    assert "## Knowledge Retrieved\n- None retrieved\n" in empty_md


def test_orchestrate_plan_text_renders_warnings_and_conflicts(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    spec = importlib.util.spec_from_file_location("orchestrate_cli", ROOT / "scripts" / "orchestrate.py")
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)

    fake_plan = {
        "task": "demo task",
        "task_type": "feature",
        "scores": {"feature": 1},
        "skills": ["backend-development"],
        "agents": ["developer"],
        "approvals": [],
        "knowledge": [
            {
                "path": "knowledge/a.md",
                "status": "deprecated",
                "score": 3.0,
                "warnings": ["doc is deprecated"],
                "conflict_note": "superseded by knowledge/b.md",
            },
            {"path": "knowledge/clean.md", "status": "stable", "score": 1.0},
        ],
    }
    monkeypatch.setattr(mod, "build_plan", lambda task, root: fake_plan)
    monkeypatch.setattr(sys, "argv", ["orchestrate.py", "plan", "demo task"])

    assert mod.main() == 0
    out = capsys.readouterr().out
    lines = out.splitlines()
    a_idx = lines.index("  - knowledge/a.md (score=3.0, status=deprecated)")
    assert lines[a_idx + 1] == "    WARN: doc is deprecated"
    assert lines[a_idx + 2] == "    CONFLICT: superseded by knowledge/b.md"
    assert out.count("    WARN:") == 1
    assert out.count("    CONFLICT:") == 1
    assert lines[-1] == "  - knowledge/clean.md (score=1.0, status=stable)"
