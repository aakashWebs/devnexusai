"""Tests for repository config validation and quality gates."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from validate_config import validate_repo_config  # noqa: E402


def test_repo_config_valid() -> None:
    assert validate_repo_config(ROOT) == []
