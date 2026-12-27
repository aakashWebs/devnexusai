"""Tests for vendor-neutral integration layer probes."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from devnexus.integrations import probe_all_integrations  # noqa: E402


def test_probe_all_integrations_returns_honest_statuses() -> None:
    rows = probe_all_integrations(ROOT)
    by_name = {r["name"]: r for r in rows}
    assert set(by_name.keys()) == {"mcp", "git", "git_hosts", "testing", "filesystem", "cicd", "docker"}
    assert by_name["git"]["status"] == "verified"
    assert by_name["filesystem"]["status"] == "verified"
    assert by_name["cicd"]["status"] == "local_template_only"
    # Generated empty/disabled MCP stubs must not claim active configured servers.
    assert by_name["mcp"]["status"] == "ide_managed"
