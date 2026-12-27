"""Self-contained CLI entrypoint for DevNexusAI (`devnexus`)."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import yaml

from devnexus import __version__
from devnexus.adapters import (
    _ensure_within,
    capability_matrix,
    detect_ide,
    format_hook_decision,
    load_manifests,
    normalize_hook_payload,
    sync_adapter,
)
from devnexus.gates import run_gates
from devnexus.guard import evaluate_tool_call, load_policy
from devnexus.integrations import probe_all_integrations
from devnexus.okf import retrieve_knowledge, validate_knowledge
from devnexus.report import render_execution_report, write_execution_report
from devnexus.router import build_plan, classify_task, load_routing
from devnexus.templates import bundled_template_dir, init_project

VALID_HOOK_FORMATS = {"antigravity", "cline", "claude-code"}

_PROJECT_INDICATORS: dict[str, str] = {
    "pyproject.toml": "python",
    "requirements.txt": "python",
    "setup.py": "python",
    "package.json": "node",
    "go.mod": "go",
    "Cargo.toml": "rust",
    "pom.xml": "java",
    "Dockerfile": "docker",
    ".gitlab-ci.yml": "gitlab-ci",
}

_REQUIRED_INIT_PATHS = (
    "AGENTS.md",
    "ai-config/devnexus.yaml",
    "ai-config/task-routing.yaml",
    "ai-config/permissions.yaml",
    "ai-config/quality-gates.yaml",
    ".agents/hooks.json",
    "knowledge/index.md",
)


def _target_path(raw: str) -> Path:
    return Path(raw).expanduser().resolve()


def _load_or_template_root(target: Path, required_rel: str, tpl_root: Path) -> Path:
    return target if (target / required_rel).exists() else tpl_root


def _cmd_init(args: argparse.Namespace) -> int:
    target = _target_path(args.target)
    try:
        result = init_project(target, force=args.force, dry_run=args.dry_run)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    payload = {"target": str(target), "dry_run": args.dry_run, **result}
    if args.json:
        print(json.dumps(payload, indent=2))
    else:
        verb = "would create" if args.dry_run else "created"
        print(f"Initialized DevNexusAI in {target}")
        print(f"  {verb}: {len(result['created'])} file(s)")
        print(f"  skipped (existing): {len(result['skipped'])} file(s)")
    return 0


def _cmd_setup(args: argparse.Namespace) -> int:
    target = _target_path(args.target)
    with bundled_template_dir() as tpl_root:
        src_root = _load_or_template_root(target, "ai-config/devnexus.yaml", tpl_root)
        # Ensure canonical agent/skill dirs exist if reading from target; fallback to template root.
        if not (src_root / ".agents" / "agents").exists():
            src_root = tpl_root
        try:
            manifests = load_manifests(src_root)
        except (OSError, ValueError, yaml.YAMLError) as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
        if args.ide != "all" and args.ide not in manifests:
            print(f"ERROR: unknown IDE adapter '{args.ide}' (expected 'all' or one of {sorted(manifests)})", file=sys.stderr)
            return 1
        ide_ids = list(manifests.keys()) if args.ide == "all" else [args.ide]
        use_cli_guard = not (target / "scripts" / "permission_guard.py").exists()
        out: dict[str, list[str]] = {}
        try:
            for ide_id in ide_ids:
                out[ide_id] = sync_adapter(
                    ide_id,
                    src_root,
                    target,
                    dry_run=args.dry_run,
                    force=args.force,
                    use_cli_guard=use_cli_guard,
                )
        except ValueError as exc:
            print(f"ERROR: {exc}", file=sys.stderr)
            return 1
    if args.json:
        print(json.dumps({"dry_run": args.dry_run, "target": str(target), "files": out}, indent=2))
    else:
        for ide_id, files in out.items():
            label = "would write" if args.dry_run else "wrote"
            print(f"{ide_id}: {label} {len(files)} file(s)")
            for f in files:
                print(f"  - {f}")
    return 0


def _check_project(target: Path) -> dict[str, Any]:
    missing: list[str] = []
    invalid_yaml: list[str] = []
    for rel in _REQUIRED_INIT_PATHS:
        p = target / rel
        if not p.exists():
            missing.append(rel)
            continue
        if p.suffix in {".yaml", ".yml"}:
            try:
                data = yaml.safe_load(p.read_text(encoding="utf-8"))
                if not isinstance(data, dict):
                    invalid_yaml.append(f"{rel}: expected mapping")
            except (OSError, yaml.YAMLError) as exc:
                invalid_yaml.append(f"{rel}: {exc}")
    hooks_error: str | None = None
    hooks_path = target / ".agents" / "hooks.json"
    if hooks_path.exists():
        try:
            if not isinstance(json.loads(hooks_path.read_text(encoding="utf-8")), dict):
                hooks_error = ".agents/hooks.json must be a JSON object"
        except (OSError, json.JSONDecodeError) as exc:
            hooks_error = str(exc)
    okf = validate_knowledge(target / "knowledge") if (target / "knowledge").exists() else None
    initialized = len(missing) == 0
    return {
        "initialized": initialized,
        "missing": missing,
        "invalid_yaml": invalid_yaml,
        "hooks_error": hooks_error,
        "okf": okf,
    }


def _cmd_doctor(args: argparse.Namespace) -> int:
    target = _target_path(args.target)
    py_ok = sys.version_info >= (3, 11)
    proj = _check_project(target)
    with bundled_template_dir() as tpl_root:
        src_root = _load_or_template_root(target, "ai-config/devnexus.yaml", tpl_root)
        ides = [detect_ide(m) for m in load_manifests(src_root).values()]
    integrations = probe_all_integrations(target)
    has_error = (
        not py_ok
        or bool(proj["invalid_yaml"])
        or bool(proj["hooks_error"])
        or bool(proj["okf"] and not proj["okf"]["ok"])
        or (args.strict and not proj["initialized"])
    )
    report = {
        "ok": not has_error,
        "version": __version__,
        "python": sys.version.split()[0],
        "python_ok": py_ok,
        "target": str(target),
        "project": proj,
        "ides": ides,
        "integrations": integrations,
    }
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        print(f"DevNexusAI doctor: {'PASS' if report['ok'] else 'FAIL'} (v{__version__})")
        print(f"  python: {report['python']} ({'ok' if py_ok else 'requires >=3.11'})")
        print(f"  target: {target} (initialized={proj['initialized']})")
        if proj["missing"]:
            print(f"  missing project files: {len(proj['missing'])} (run 'devnexus init')")
        for err in proj["invalid_yaml"]:
            print(f"  ERROR yaml: {err}")
        if proj["hooks_error"]:
            print(f"  ERROR hooks: {proj['hooks_error']}")
        if proj["okf"]:
            okf = proj["okf"]
            print(f"  okf: {'PASS' if okf['ok'] else 'FAIL'} (concepts={okf['concept_count']}, errors={okf['error_count']}, warnings={okf['warning_count']})")
        detected = [r["id"] for r in ides if r["detected"]]
        print(f"  ides detected: {', '.join(detected) or 'none'}")
    return 0 if report["ok"] else 1


def _cmd_analyse(args: argparse.Namespace) -> int:
    target = _target_path(args.target)
    if not target.is_dir():
        print(f"ERROR: target directory does not exist: {target}", file=sys.stderr)
        return 1
    found_files: list[str] = []
    stacks: set[str] = set()
    for rel, stack in _PROJECT_INDICATORS.items():
        if (target / rel).exists():
            found_files.append(rel)
            stacks.add(stack)
    if (target / ".github" / "workflows").is_dir():
        found_files.append(".github/workflows/")
        stacks.add("github-actions")
    has_tests = any((target / d).is_dir() for d in ("tests", "test", "__tests__"))
    proj = _check_project(target)
    result: dict[str, Any] = {
        "target": str(target),
        "stacks": sorted(stacks),
        "manifests": found_files,
        "has_tests_dir": has_tests,
        "devnexus_initialized": proj["initialized"],
        "missing_devnexus_files": proj["missing"],
    }
    if args.task:
        with bundled_template_dir() as tpl_root:
            cfg_root = _load_or_template_root(target, "ai-config/task-routing.yaml", tpl_root)
            routing_path = cfg_root / "ai-config" / "task-routing.yaml"
            plan_root = target if (target / "knowledge").exists() else tpl_root
            result["task_plan"] = build_plan(args.task, plan_root, routing_path=routing_path)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Project analysis: {target}")
        print(f"  stacks:      {', '.join(result['stacks']) or 'unknown'}")
        print(f"  manifests:   {', '.join(found_files) or 'none'}")
        print(f"  tests dir:   {'yes' if has_tests else 'no'}")
        print(f"  initialized: {'yes' if proj['initialized'] else 'no'}")
        if args.task and "task_plan" in result:
            tp = result["task_plan"]
            print(f"  task type:   {tp['task_type']}")
            print(f"  skills:      {', '.join(tp['skills'])}")
            print(f"  agents:      {', '.join(tp['agents'])}")
    return 0


def _cmd_classify(args: argparse.Namespace) -> int:
    target = _target_path(args.target)
    with bundled_template_dir() as tpl_root:
        cfg_root = _load_or_template_root(target, "ai-config/task-routing.yaml", tpl_root)
        cfg = load_routing(cfg_root / "ai-config" / "task-routing.yaml")
    task_type, scores = classify_task(args.task, cfg)
    out = {"task": args.task, "task_type": task_type, "scores": scores}
    print(json.dumps(out, indent=2) if args.json else f"{task_type} (scores={scores})")
    return 0


def _cmd_plan(args: argparse.Namespace) -> int:
    target = _target_path(args.target)
    with bundled_template_dir() as tpl_root:
        cfg_root = _load_or_template_root(target, "ai-config/task-routing.yaml", tpl_root)
        routing_path = cfg_root / "ai-config" / "task-routing.yaml"
        know_root = target if (target / "knowledge").exists() else tpl_root
        plan = build_plan(args.task, know_root, routing_path=routing_path)
    report_path: Path | None = None
    if args.write_report:
        task_id = args.task_id or f"TASK-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"
        content = render_execution_report(task_id, plan, tools_used=["devnexus plan"])
        report_path = write_execution_report(target, task_id, content)
        plan["report_path"] = report_path.relative_to(target).as_posix()
    if args.json:
        print(json.dumps(plan, indent=2))
    else:
        print(f"Task type: {plan['task_type']}")
        print(f"Skills:    {', '.join(plan['skills'])}")
        print(f"Agents:    {', '.join(plan['agents'])}")
        print(f"Approvals: {', '.join(plan['approvals']) or 'none'}")
        if report_path:
            print(f"Report:    {plan['report_path']}")
    return 0


def _cmd_retrieve(args: argparse.Namespace) -> int:
    target = _target_path(args.target)
    with bundled_template_dir() as tpl_root:
        know_root = target / "knowledge" if (target / "knowledge").exists() else tpl_root / "knowledge"
        results = retrieve_knowledge(know_root, args.query, domains=args.domain, limit=args.limit)
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        if not results:
            print("No matching knowledge documents.")
        for r in results:
            print(f"[{r['score']}] {r['path']} ({r['type']}, {r['status']}) - {r['title']}")
    return 0


def _cmd_validate(args: argparse.Namespace) -> int:
    target = _target_path(args.target)
    know_dir = target / "knowledge"
    result = validate_knowledge(know_dir, strict=args.strict)
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(
            f"OKF validation: {status} "
            f"(files={result['total_files']}, concepts={result['concept_count']}, "
            f"errors={result['error_count']}, warnings={result['warning_count']})"
        )
    return 0 if result["ok"] else 1


def _cmd_guard(argv: list[str]) -> int:
    # Always exit 0 with valid JSON per hook contracts (never argparse exit 2).
    fmt = "antigravity"
    target = Path.cwd().resolve()
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg == "--format" and i + 1 < len(argv):
            fmt = argv[i + 1]
            i += 2
            continue
        if arg.startswith("--format="):
            fmt = arg.split("=", 1)[1]
        elif arg == "--target" and i + 1 < len(argv):
            target = _target_path(argv[i + 1])
            i += 2
            continue
        elif arg.startswith("--target="):
            target = _target_path(arg.split("=", 1)[1])
        i += 1
    if fmt not in VALID_HOOK_FORMATS:
        sys.stdout.write(json.dumps({"decision": "deny", "reason": f"Unsupported hook format: {fmt}"}))
        return 0
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
        normalized = normalize_hook_payload(payload, fmt=fmt)
        policy_path = target / "ai-config" / "permissions.yaml"
        if policy_path.exists():
            policy = load_policy(policy_path)
        else:
            with bundled_template_dir() as tpl_root:
                policy = load_policy(tpl_root / "ai-config" / "permissions.yaml")
        decision = evaluate_tool_call(normalized, policy)
    except Exception as exc:  # fail closed on guard or policy error
        decision = {"decision": "deny", "reason": f"Permission guard error: {exc}"}
    sys.stdout.write(json.dumps(format_hook_decision(decision, fmt=fmt)))
    return 0


def _cmd_detect(args: argparse.Namespace) -> int:
    with bundled_template_dir() as tpl_root:
        rows = [detect_ide(m) for m in load_manifests(tpl_root).values()]
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        for r in rows:
            print(f"{r['id']:12} detected={str(r['detected']):5} status={r['runtime_status']}")
    return 0


def _cmd_matrix(args: argparse.Namespace) -> int:
    with bundled_template_dir() as tpl_root:
        rows = capability_matrix(tpl_root)
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        for r in rows:
            sup = sum(1 for v in r["capabilities"].values() if v == "supported")
            part = sum(1 for v in r["capabilities"].values() if v == "partial")
            unsup = sum(1 for v in r["capabilities"].values() if v == "unsupported")
            unv = sum(1 for v in r["capabilities"].values() if v == "not_verified")
            print(f"{r['id']:12} [{r['runtime_status']:19}] supported={sup} partial={part} unsupported={unsup} not_verified={unv}")
    return 0


def _cmd_integrations(args: argparse.Namespace) -> int:
    rows = probe_all_integrations(_target_path(args.target))
    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        for r in rows:
            print(f"{r['name']:12} status={r['status']}")
    return 0


def _cmd_gates(args: argparse.Namespace) -> int:
    target = _target_path(args.target)
    try:
        out_path = _ensure_within(target, target / args.out)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    result = run_gates(target)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"Quality gates: {'PASS' if result['ok'] else 'FAIL'} (passed={result['passed']}, failed={result['failed']}, skipped={result['skipped']})")
    return 0 if result["ok"] else 1


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="devnexus",
        description="DevNexusAI IDE-agnostic orchestration CLI. Hook command: 'devnexus guard [--format antigravity|cline|claude-code]'.",
    )
    parser.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_init = sub.add_parser("init", help="Initialize DevNexusAI starter files in a project.")
    p_init.add_argument("--target", default=".", help="Target project directory.")
    p_init.add_argument("--dry-run", action="store_true")
    p_init.add_argument("--force", action="store_true", help="Overwrite existing files.")
    p_init.add_argument("--json", action="store_true")
    p_init.set_defaults(func=_cmd_init)

    p_setup = sub.add_parser("setup", help="Generate native IDE config files.")
    p_setup.add_argument("--ide", default="all", help="Adapter id or 'all' (default).")
    p_setup.add_argument("--target", default=".", help="Target project directory.")
    p_setup.add_argument("--dry-run", action="store_true")
    p_setup.add_argument("--force", action="store_true", help="Overwrite non-generated existing files.")
    p_setup.add_argument("--json", action="store_true")
    p_setup.set_defaults(func=_cmd_setup)

    p_doc = sub.add_parser("doctor", help="Check Python runtime, IDE detection, and project health.")
    p_doc.add_argument("--target", default=".", help="Target project directory.")
    p_doc.add_argument("--strict", action="store_true", help="Fail if project is not initialized.")
    p_doc.add_argument("--json", action="store_true")
    p_doc.set_defaults(func=_cmd_doctor)

    p_an = sub.add_parser("analyse", help="Analyse project structure and optionally classify a task.")
    p_an.add_argument("--target", default=".", help="Target project directory.")
    p_an.add_argument("--task", default=None, help="Optional task description to route.")
    p_an.add_argument("--json", action="store_true")
    p_an.set_defaults(func=_cmd_analyse)

    p_cls = sub.add_parser("classify", help="Classify a developer task.")
    p_cls.add_argument("task")
    p_cls.add_argument("--target", default=".")
    p_cls.add_argument("--json", action="store_true")
    p_cls.set_defaults(func=_cmd_classify)

    p_plan = sub.add_parser("plan", help="Generate a task routing plan and optional report.")
    p_plan.add_argument("task")
    p_plan.add_argument("--target", default=".")
    p_plan.add_argument("--task-id", default=None)
    p_plan.add_argument("--write-report", action="store_true")
    p_plan.add_argument("--json", action="store_true")
    p_plan.set_defaults(func=_cmd_plan)

    p_ret = sub.add_parser("retrieve", help="Search OKF v0.3 knowledge documents.")
    p_ret.add_argument("query")
    p_ret.add_argument("--target", default=".")
    p_ret.add_argument("--domain", action="append", default=None)
    p_ret.add_argument("--limit", type=int, default=5)
    p_ret.add_argument("--json", action="store_true")
    p_ret.set_defaults(func=_cmd_retrieve)

    p_val = sub.add_parser("validate", help="Validate OKF v0.3 knowledge documents.")
    p_val.add_argument("--target", default=".")
    p_val.add_argument("--strict", action="store_true")
    p_val.add_argument("--json", action="store_true")
    p_val.set_defaults(func=_cmd_validate)

    p_det = sub.add_parser("detect", help="Detect installed IDEs.")
    p_det.add_argument("--json", action="store_true")
    p_det.set_defaults(func=_cmd_detect)

    p_mat = sub.add_parser("matrix", help="Print IDE capability matrix.")
    p_mat.add_argument("--json", action="store_true")
    p_mat.set_defaults(func=_cmd_matrix)

    p_int = sub.add_parser("integrations", help="Probe local integrations.")
    p_int.add_argument("--target", default=".")
    p_int.add_argument("--json", action="store_true")
    p_int.set_defaults(func=_cmd_integrations)

    p_gat = sub.add_parser("gates", help="Run configured quality gates.")
    p_gat.add_argument("--target", default=".")
    p_gat.add_argument("--out", default="artifacts/test-results/quality-gates-latest.json")
    p_gat.add_argument("--json", action="store_true")
    p_gat.set_defaults(func=_cmd_gates)

    return parser


def main(argv: list[str] | None = None) -> int:
    raw = list(sys.argv[1:] if argv is None else argv)
    # Bypass argparse for `guard` so invalid flags never exit 2 on hook calls.
    if raw and raw[0] == "guard":
        return _cmd_guard(raw[1:])
    parser = build_parser()
    args = parser.parse_args(raw)
    return int(args.func(args))


if __name__ == "__main__":
    raise SystemExit(main())
