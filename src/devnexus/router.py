"""Deterministic task classifier and route selector."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

from devnexus.okf import retrieve_knowledge

WORD_RE = re.compile(r"[a-z0-9]+")


def load_routing(config_path: Path) -> dict[str, Any]:
    data = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or not isinstance(data.get("routes"), dict) or not data["routes"]:
        raise ValueError(f"invalid routing config: {config_path}")
    default_type = data.get("default_task_type", "feature")
    if default_type not in data["routes"]:
        raise ValueError(f"default_task_type '{default_type}' not in routes")
    return data


def classify_task(task: str, routing_cfg: dict[str, Any]) -> tuple[str, dict[str, int]]:
    task_low = task.lower()
    words = set(WORD_RE.findall(task_low))
    scores: dict[str, int] = {}

    for task_type, spec in routing_cfg["routes"].items():
        score = 0
        for kw in spec.get("keywords", []):
            kw_low = str(kw).lower()
            if " " in kw_low:
                if re.search(rf"\b{re.escape(kw_low)}\b", task_low):
                    score += 3
            elif not kw_low.isalnum():
                if kw_low in task_low:
                    score += 2
            elif kw_low in words:
                score += 2
        if score:
            scores[task_type] = score

    if not scores:
        return str(routing_cfg.get("default_task_type", "feature")), scores

    priority = [
        "bug_fix",
        "database",
        "devops",
        "code_review",
        "testing",
        "documentation",
        "refactoring",
        "feature",
    ]
    best = max(
        scores.items(),
        key=lambda kv: (kv[1], -(priority.index(kv[0]) if kv[0] in priority else 99)),
    )[0]
    return best, scores


def build_plan(
    task: str,
    repo_root: Path,
    routing_path: Path | None = None,
    knowledge_limit: int = 5,
) -> dict[str, Any]:
    routing_path = routing_path or (repo_root / "ai-config" / "task-routing.yaml")
    cfg = load_routing(routing_path)
    task_type, scores = classify_task(task, cfg)
    route = cfg["routes"][task_type]

    knowledge = retrieve_knowledge(
        repo_root / "knowledge",
        query=task,
        domains=route.get("knowledge_domains"),
        limit=knowledge_limit,
    )
    return {
        "task": task,
        "task_type": task_type,
        "scores": scores,
        "knowledge_domains": list(route.get("knowledge_domains", [])),
        "knowledge": knowledge,
        "skills": list(route.get("skills", [])),
        "agents": list(route.get("agents", [])),
        "approvals": list(route.get("approvals", [])),
    }
