"""Bundled framework template access via importlib.resources."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from importlib.resources import as_file, files
from importlib.resources.abc import Traversable
from pathlib import Path

from devnexus.adapters import _ensure_within

# Maps packaged template path (non-hidden for reliable wheel/sdist packaging)
# to destination path inside a user project.
_PREFIX_MAP: tuple[tuple[str, str], ...] = (
    ("agents/", ".agents/agents/"),
    ("skills/", ".agents/skills/"),
)
_EXACT_MAP: dict[str, str] = {
    "hooks.json": ".agents/hooks.json",
}


def template_traversable() -> Traversable:
    return files("devnexus").joinpath("templates")


@contextmanager
def bundled_template_dir() -> Iterator[Path]:
    """Yield a filesystem Path to bundled templates (works for zipped wheels too)."""
    with as_file(template_traversable()) as root:
        yield root


def _map_target_rel(rel: str) -> str:
    if rel in _EXACT_MAP:
        return _EXACT_MAP[rel]
    for src_prefix, dst_prefix in _PREFIX_MAP:
        if rel.startswith(src_prefix):
            return dst_prefix + rel[len(src_prefix) :]
    return rel


def _iter_template_files(root: Path) -> list[tuple[str, Path]]:
    out: list[tuple[str, Path]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or "__pycache__" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        out.append((_map_target_rel(rel), path))
    return out


def init_project(target_root: Path, force: bool = False, dry_run: bool = False) -> dict[str, list[str]]:
    """Copy bundled starter framework files into target_root without overwriting existing files."""
    created: list[str] = []
    skipped: list[str] = []
    with bundled_template_dir() as tpl_root:
        for rel, src in _iter_template_files(tpl_root):
            dest = _ensure_within(target_root, target_root / rel)
            if dest.exists() and not force:
                skipped.append(rel)
                continue
            created.append(rel)
            if not dry_run:
                dest.parent.mkdir(parents=True, exist_ok=True)
                content = src.read_text(encoding="utf-8")
                with dest.open("w", encoding="utf-8", newline="\n") as fh:
                    fh.write(content)
    return {"created": created, "skipped": skipped}
