"""CLI: Validate YAML configs, hooks.json, skills, agents, and rule sizes."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from devnexus.okf import parse_frontmatter  # noqa: E402

MAX_RULE_BYTES = 24_000


def validate_repo_config(root: Path = ROOT) -> list[str]:
    errors: list[str] = []

    for rule_name in ("AGENTS.md", "GEMINI.md"):
        p = root / rule_name
        if not p.exists():
            errors.append(f"missing {rule_name}")
        elif p.stat().st_size > MAX_RULE_BYTES:
            errors.append(f"{rule_name} exceeds 24 KB limit ({p.stat().st_size} bytes)")

    for rel in ("ai-config/task-routing.yaml", "ai-config/permissions.yaml", "ai-config/quality-gates.yaml", ".gitlab-ci.yml"):
        p = root / rel
        if not p.exists():
            errors.append(f"missing {rel}")
            continue
        try:
            data = yaml.safe_load(p.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                errors.append(f"{rel} must parse to a YAML mapping")
        except yaml.YAMLError as exc:
            errors.append(f"{rel} invalid YAML: {exc}")

    hooks_path = root / ".agents" / "hooks.json"
    if not hooks_path.exists():
        errors.append("missing .agents/hooks.json")
    else:
        try:
            hooks = json.loads(hooks_path.read_text(encoding="utf-8"))
            if not isinstance(hooks, dict) or not hooks:
                errors.append(".agents/hooks.json must be a non-empty JSON object")
        except json.JSONDecodeError as exc:
            errors.append(f".agents/hooks.json invalid JSON: {exc}")

    skills_dir = root / ".agents" / "skills"
    if not skills_dir.exists():
        errors.append("missing .agents/skills")
    else:
        skill_files = sorted(skills_dir.glob("*/SKILL.md"))
        if not skill_files:
            errors.append("no SKILL.md files found under .agents/skills")
        for sf in skill_files:
            meta, _, err = parse_frontmatter(sf.read_text(encoding="utf-8"))
            if err or not meta:
                errors.append(f"{sf.relative_to(root).as_posix()}: invalid frontmatter ({err})")
                continue
            for req in ("name", "description"):
                if not str(meta.get(req, "")).strip():
                    errors.append(f"{sf.relative_to(root).as_posix()}: missing '{req}'")
            if meta.get("name") != sf.parent.name:
                errors.append(f"{sf.relative_to(root).as_posix()}: name '{meta.get('name')}' != dir '{sf.parent.name}'")

    agents_dir = root / ".agents" / "agents"
    if not agents_dir.exists():
        errors.append("missing .agents/agents")
    else:
        agent_files = sorted(agents_dir.glob("*.md"))
        if not agent_files:
            errors.append("no agent markdown files found under .agents/agents")
        for af in agent_files:
            meta, _, err = parse_frontmatter(af.read_text(encoding="utf-8"))
            if err or not meta:
                errors.append(f"{af.relative_to(root).as_posix()}: invalid frontmatter ({err})")
                continue
            for req in ("name", "description"):
                if not str(meta.get(req, "")).strip():
                    errors.append(f"{af.relative_to(root).as_posix()}: missing '{req}'")

    # Ensure every skill/agent referenced in task-routing.yaml actually exists.
    routing_path = root / "ai-config" / "task-routing.yaml"
    if routing_path.exists():
        routing = yaml.safe_load(routing_path.read_text(encoding="utf-8")) or {}
        known_skills = {p.parent.name for p in (root / ".agents" / "skills").glob("*/SKILL.md")}
        known_agents = {p.stem for p in (root / ".agents" / "agents").glob("*.md")}
        for route_name, spec in (routing.get("routes") or {}).items():
            for s in spec.get("skills", []):
                if s not in known_skills:
                    errors.append(f"route '{route_name}' references missing skill '{s}'")
            for a in spec.get("agents", []):
                if a not in known_agents:
                    errors.append(f"route '{route_name}' references missing agent '{a}'")

    # Validate centralized IDE-agnostic manifest and all adapter manifests.
    devnexus_path = root / "ai-config" / "devnexus.yaml"
    if not devnexus_path.exists():
        errors.append("missing ai-config/devnexus.yaml")
    else:
        try:
            dcfg = yaml.safe_load(devnexus_path.read_text(encoding="utf-8"))
        except yaml.YAMLError as exc:
            errors.append(f"ai-config/devnexus.yaml invalid YAML: {exc}")
            dcfg = None
        if isinstance(dcfg, dict):
            req_caps = dcfg.get("required_capabilities") or []
            valid_statuses = {"supported", "partial", "unsupported", "not_verified"}
            req_keys = ("id", "name", "official_docs", "verified_date", "detection", "native_paths", "capabilities", "fallbacks")
            known_skills = {p.parent.name for p in (root / ".agents" / "skills").glob("*/SKILL.md")}
            known_agents = {p.stem for p in (root / ".agents" / "agents").glob("*.md")}
            for a in dcfg.get("agents") or []:
                if isinstance(a, dict) and a.get("id") not in known_agents:
                    errors.append(f"devnexus.yaml references missing agent '{a.get('id')}'")
            for s in dcfg.get("skills") or []:
                if s not in known_skills:
                    errors.append(f"devnexus.yaml references missing skill '{s}'")
            seen_ids: set[str] = set()
            for entry in dcfg.get("adapters") or []:
                if not isinstance(entry, dict) or not entry.get("id") or not entry.get("manifest"):
                    errors.append(f"invalid adapter entry in devnexus.yaml: {entry}")
                    continue
                aid = str(entry["id"])
                if aid in seen_ids:
                    errors.append(f"duplicate adapter id '{aid}' in devnexus.yaml")
                seen_ids.add(aid)
                mpath = (root / str(entry["manifest"])).resolve()
                if not mpath.is_relative_to(root.resolve()) or not mpath.is_file():
                    errors.append(f"missing or invalid adapter manifest: {entry.get('manifest')}")
                    continue
                try:
                    mdata = yaml.safe_load(mpath.read_text(encoding="utf-8"))
                except (OSError, yaml.YAMLError) as exc:
                    errors.append(f"{entry.get('manifest')} invalid YAML: {exc}")
                    continue
                if not isinstance(mdata, dict) or mdata.get("id") != aid:
                    errors.append(f"adapter manifest id mismatch: {entry.get('manifest')}")
                    continue
                for rk in req_keys:
                    if rk not in mdata:
                        errors.append(f"adapter '{aid}' missing required key '{rk}'")
                caps = mdata.get("capabilities") or {}
                for c in req_caps:
                    if c not in caps:
                        errors.append(f"adapter '{aid}' missing capability '{c}'")
                    elif caps[c] not in valid_statuses:
                        errors.append(f"adapter '{aid}' invalid status '{caps[c]}' for '{c}'")

    return errors


def main() -> int:
    errors = validate_repo_config(ROOT)
    if errors:
        print(f"Config validation: FAIL ({len(errors)} errors)")
        for e in errors:
            print(f"  ERROR: {e}")
        return 1
    print("Config validation: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
