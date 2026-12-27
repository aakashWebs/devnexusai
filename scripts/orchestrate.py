"""CLI: Classify tasks, select knowledge/skills/agents, and write reports."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from devnexus.report import render_execution_report, write_execution_report  # noqa: E402
from devnexus.router import build_plan, classify_task, load_routing  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="DevNexusAI task classifier and planner.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_cls = sub.add_parser("classify", help="Classify a task.")
    p_cls.add_argument("task")
    p_cls.add_argument("--json", action="store_true")

    p_plan = sub.add_parser("plan", help="Generate routing plan and optional report.")
    p_plan.add_argument("task")
    p_plan.add_argument("--task-id", default=None)
    p_plan.add_argument("--write-report", action="store_true")
    p_plan.add_argument("--json", action="store_true")

    args = parser.parse_args()

    if args.cmd == "classify":
        cfg = load_routing(ROOT / "ai-config" / "task-routing.yaml")
        task_type, scores = classify_task(args.task, cfg)
        out = {"task": args.task, "task_type": task_type, "scores": scores}
        print(json.dumps(out, indent=2) if args.json else f"{task_type} (scores={scores})")
        return 0

    plan = build_plan(args.task, ROOT)
    report_path = None
    if args.write_report:
        task_id = args.task_id or f"TASK-{datetime.now(timezone.utc).strftime('%Y%m%d-%H%M%S')}"
        content = render_execution_report(task_id, plan, tools_used=["scripts/orchestrate.py"])
        report_path = write_execution_report(ROOT, task_id, content)
        plan["report_path"] = report_path.relative_to(ROOT).as_posix()

    if args.json:
        print(json.dumps(plan, indent=2))
    else:
        print(f"Task type: {plan['task_type']}")
        print(f"Skills:    {', '.join(plan['skills'])}")
        print(f"Agents:    {', '.join(plan['agents'])}")
        print(f"Approvals: {', '.join(plan['approvals']) or 'none'}")
        print("Knowledge:")
        for k in plan["knowledge"]:
            print(f"  - {k['path']} (score={k['score']}, status={k['status']})")
            for w in k.get("warnings") or []:
                print(f"    WARN: {w}")
            if k.get("conflict_note"):
                print(f"    CONFLICT: {k['conflict_note']}")
        if report_path:
            print(f"Report:    {plan['report_path']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
