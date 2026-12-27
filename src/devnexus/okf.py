"""OKF v0.3 concept parser, validator, and retriever."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from pathlib import Path
from typing import Any

import yaml

VALID_STATUSES = {"draft", "stable", "deprecated", "expired"}
FRONTMATTER_RE = re.compile(r"\A---\s*\r?\n(.*?)\r?\n---\s*(?:\r?\n|\Z)", re.DOTALL)
TOKEN_RE = re.compile(r"[a-z0-9][a-z0-9_-]{1,}")
RESERVED_NON_CONCEPTS = {"index.md", "readme.md"}


@dataclass
class KnowledgeDoc:
    path: str
    meta: dict[str, Any]
    body: str
    is_concept: bool
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def parse_frontmatter(text: str) -> tuple[dict[str, Any] | None, str, str | None]:
    match = FRONTMATTER_RE.match(text)
    if not match:
        return None, text, None
    try:
        data = yaml.safe_load(match.group(1))
    except yaml.YAMLError as exc:
        return None, text[match.end() :], f"invalid YAML frontmatter: {exc}"
    if not isinstance(data, dict):
        return None, text[match.end() :], "frontmatter must be a YAML mapping"
    return data, text[match.end() :], None


def _parse_rfc3339(value: Any) -> datetime | None:
    if isinstance(value, datetime):
        return value if value.tzinfo else value.replace(tzinfo=timezone.utc)
    if isinstance(value, date):
        return datetime(value.year, value.month, value.day, tzinfo=timezone.utc)
    if not isinstance(value, str):
        return None
    raw = value.strip()
    if raw.endswith("Z"):
        raw = raw[:-1] + "+00:00"
    try:
        dt = datetime.fromisoformat(raw)
    except ValueError:
        return None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _as_list(value: Any) -> list[Any]:
    return value if isinstance(value, list) else []


def load_knowledge(root: Path, now: datetime | None = None) -> list[KnowledgeDoc]:
    now = now or datetime.now(timezone.utc)
    docs: list[KnowledgeDoc] = []
    if not root.exists():
        return docs

    for path in sorted(root.rglob("*.md")):
        rel = path.relative_to(root).as_posix()
        try:
            text = path.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeDecodeError) as exc:
            docs.append(KnowledgeDoc(rel, {}, "", False, errors=[f"read error: {exc}"]))
            continue

        meta, body, parse_err = parse_frontmatter(text)
        if parse_err:
            docs.append(KnowledgeDoc(rel, {}, body, False, errors=[parse_err]))
            continue

        if not meta or "type" not in meta:
            docs.append(KnowledgeDoc(rel, meta or {}, body, False))
            continue

        errors: list[str] = []
        warnings: list[str] = []

        if not isinstance(meta["type"], str) or not meta["type"].strip():
            errors.append("frontmatter 'type' must be a non-empty string")

        status = meta.get("status")
        if status is None:
            warnings.append("missing recommended 'status'")
        elif status not in VALID_STATUSES:
            errors.append(f"invalid status '{status}' (expected one of {sorted(VALID_STATUSES)})")

        if not meta.get("sources"):
            warnings.append("missing recommended 'sources'")
        if not meta.get("verified"):
            warnings.append("missing recommended 'verified'")

        stale_after = meta.get("stale_after")
        if stale_after is None:
            warnings.append("missing recommended 'stale_after'")
        else:
            dt = _parse_rfc3339(stale_after)
            if dt is None:
                errors.append(f"invalid RFC 3339 stale_after '{stale_after}'")
            elif dt < now:
                warnings.append(f"document is stale (stale_after={stale_after})")

        if path.name.lower() in RESERVED_NON_CONCEPTS:
            warnings.append("reserved filename carries concept frontmatter")

        docs.append(KnowledgeDoc(rel, meta, body, True, warnings=warnings, errors=errors))

    ids = {str(d.meta["id"]) for d in docs if d.is_concept and d.meta.get("id") is not None}
    seen_ids: dict[str, str] = {}
    for d in docs:
        if not d.is_concept:
            continue
        doc_id = d.meta.get("id")
        if doc_id is not None:
            doc_id_str = str(doc_id)
            if doc_id_str in seen_ids:
                d.errors.append(f"duplicate id '{doc_id_str}' (also in {seen_ids[doc_id_str]})")
            seen_ids[doc_id_str] = d.path
        for rel_id in _as_list(d.meta.get("related")):
            if str(rel_id) not in ids:
                d.warnings.append(f"unresolved related id '{rel_id}'")
    return docs


def validate_knowledge(root: Path, now: datetime | None = None, strict: bool = False) -> dict[str, Any]:
    docs = load_knowledge(root, now=now)
    concepts = [d for d in docs if d.is_concept]
    errors = [{"path": d.path, "message": m} for d in docs for m in d.errors]
    warnings = [{"path": d.path, "message": m} for d in docs for m in d.warnings]
    ok = len(errors) == 0 and (not strict or len(warnings) == 0)
    return {
        "ok": ok,
        "strict": strict,
        "total_files": len(docs),
        "concept_count": len(concepts),
        "error_count": len(errors),
        "warning_count": len(warnings),
        "errors": errors,
        "warnings": warnings,
    }


def _tokens(text: str) -> set[str]:
    return set(TOKEN_RE.findall(text.lower()))


def retrieve_knowledge(
    root: Path,
    query: str,
    domains: list[str] | None = None,
    limit: int = 5,
    now: datetime | None = None,
) -> list[dict[str, Any]]:
    limit = max(0, limit)
    if limit == 0:
        return []
    docs = [d for d in load_knowledge(root, now=now) if d.is_concept and not d.errors]
    q_tokens = _tokens(query)
    domain_set = {d.lower() for d in domains} if domains else None

    ranked: list[tuple[float, dict[str, Any]]] = []
    for d in docs:
        domain = str(d.meta.get("domain", d.path.split("/")[0])).lower()
        tags = " ".join(str(t) for t in _as_list(d.meta.get("tags")))
        title = str(d.meta.get("title", ""))
        desc = str(d.meta.get("description", ""))
        hay_meta = _tokens(f"{d.meta.get('id', '')} {domain} {tags} {title} {desc}")
        hay_body = _tokens(d.body)

        score = 0.0
        if domain_set and domain in domain_set:
            score += 3.0
        if q_tokens:
            score += 2.5 * len(q_tokens & hay_meta)
            score += 0.5 * len(q_tokens & hay_body)
        elif not domain_set:
            score = 1.0

        if score <= 0:
            continue

        status = str(d.meta.get("status", "unknown"))
        if status == "stable":
            score += 1.0
        elif status in {"deprecated", "expired"}:
            score -= 1.0

        sources = [
            s.get("resource")
            for s in _as_list(d.meta.get("sources"))
            if isinstance(s, dict) and s.get("resource")
        ]
        ranked.append(
            (
                score,
                {
                    "id": str(d.meta.get("id", d.path)),
                    "path": f"knowledge/{d.path}",
                    "domain": domain,
                    "type": d.meta.get("type"),
                    "title": title or d.path,
                    "status": status,
                    "score": round(score, 2),
                    "warnings": d.warnings,
                    "sources": sources,
                },
            )
        )

    ranked.sort(key=lambda item: (-item[0], item[1]["path"]))

    # Compute conflicts across all ranked matches before slicing to `limit`.
    statuses_by_domain: dict[str, set[str]] = {}
    for _, item in ranked:
        statuses_by_domain.setdefault(item["domain"], set()).add(item["status"])
    results = [item for _, item in ranked[:limit]]
    for r in results:
        dom_statuses = statuses_by_domain[r["domain"]]
        if len(dom_statuses) > 1 and "stable" in dom_statuses:
            r["conflict_note"] = f"domain '{r['domain']}' has mixed statuses: {sorted(dom_statuses)}"
    return results
