"""Tests for OKF v0.3 validation and retrieval."""

from __future__ import annotations

import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from devnexus.okf import retrieve_knowledge, validate_knowledge  # noqa: E402


def test_repo_knowledge_valid() -> None:
    res = validate_knowledge(ROOT / "knowledge")
    assert res["ok"] is True
    assert res["concept_count"] == 10
    assert res["error_count"] == 0


def test_validation_flags_bad_type_stale_and_duplicate(tmp_path: Path) -> None:
    (tmp_path / "index.md").write_text("# Index\nNo frontmatter.\n", encoding="utf-8")
    (tmp_path / "bad.md").write_text("---\ntype: ''\nstatus: invalid\n---\nBody\n", encoding="utf-8")
    (tmp_path / "a.md").write_text(
        "---\nid: dup\ntype: Note\nstatus: stable\nstale_after: '2020-01-01T00:00:00Z'\nsources:\n  - id: s\nverified:\n  - by: t\n---\nA\n",
        encoding="utf-8",
    )
    (tmp_path / "b.md").write_text(
        "---\nid: dup\ntype: Note\nstatus: stable\nrelated: [missing-id]\n---\nB\n",
        encoding="utf-8",
    )
    res = validate_knowledge(tmp_path, now=datetime(2026, 12, 27, tzinfo=timezone.utc))
    assert res["ok"] is False
    msgs = [e["message"] for e in res["errors"]]
    assert any("non-empty string" in m for m in msgs)
    assert any("invalid status" in m for m in msgs)
    assert any("duplicate id" in m for m in msgs)
    wmsgs = [w["message"] for w in res["warnings"]]
    assert any("stale" in m for m in wmsgs)
    assert any("unresolved related id" in m for m in wmsgs)


def test_retrieval_prefers_relevant_and_flags_conflict(tmp_path: Path) -> None:
    dom = tmp_path / "api"
    dom.mkdir()
    (dom / "stable.md").write_text(
        "---\nid: api-v2\ntype: Contract\ntitle: API Contract\ndomain: api\nstatus: stable\ntags: [auth]\n---\nauth contract\n",
        encoding="utf-8",
    )
    (dom / "old.md").write_text(
        "---\nid: api-v1\ntype: Contract\ntitle: Old API\ndomain: api\nstatus: deprecated\ntags: [auth]\n---\nold auth contract\n",
        encoding="utf-8",
    )
    hits = retrieve_knowledge(tmp_path, "auth contract", domains=["api"], limit=5)
    assert hits[0]["id"] == "api-v2"
    assert "conflict_note" in hits[0]


def test_strict_mode_fails_on_warnings(tmp_path: Path) -> None:
    (tmp_path / "draft.md").write_text("---\ntype: Note\n---\nMissing status/sources/stale_after\n", encoding="utf-8")
    assert validate_knowledge(tmp_path, strict=False)["ok"] is True
    strict_res = validate_knowledge(tmp_path, strict=True)
    assert strict_res["ok"] is False
    assert strict_res["warning_count"] >= 1


def test_unquoted_date_and_int_duplicate_id_and_parse_error_excluded(tmp_path: Path) -> None:
    (tmp_path / "a.md").write_text(
        "---\nid: 123\ntype: Note\nstatus: stable\nstale_after: 2028-01-01\nsources:\n  - id: s\n    resource: r\nverified:\n  - by: t\n---\nalpha\n",
        encoding="utf-8",
    )
    (tmp_path / "b.md").write_text(
        "---\nid: '123'\ntype: Note\nstatus: stable\nstale_after: 2028-01-01\nsources:\n  - id: s\n    resource: r\nverified:\n  - by: t\n---\nbeta\n",
        encoding="utf-8",
    )
    (tmp_path / "broken.md").write_text("---\ntype: [unclosed\n---\nalpha\n", encoding="utf-8")
    res = validate_knowledge(tmp_path)
    assert any("duplicate id '123'" in e["message"] for e in res["errors"])
    hits = retrieve_knowledge(tmp_path, "alpha", limit=5)
    assert all(h["path"] != "knowledge/broken.md" for h in hits)
    assert retrieve_knowledge(tmp_path, "alpha", limit=-1) == []
