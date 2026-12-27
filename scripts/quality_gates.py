"""CLI: Execute DevNexusAI quality gates and save JSON evidence."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from devnexus.adapters import _ensure_within  # noqa: E402
from devnexus.gates import run_gates  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Run DevNexusAI quality gates.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument(
        "--out",
        default="artifacts/test-results/quality-gates-latest.json",
        help="Output JSON report path relative to repo root.",
    )
    args = parser.parse_args()

    try:
        out_path = _ensure_within(ROOT, ROOT / args.out)
    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    result = run_gates(ROOT)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2), encoding="utf-8")

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(
            f"Quality gates: {status} "
            f"(passed={result['passed']}, failed={result['failed']}, skipped={result['skipped']})"
        )
        for r in result["results"]:
            extra = f" - {r['reason']}" if r.get("reason") else ""
            print(f"  [{r['status'].upper():4}] {r['id']}{extra}")
            if r["status"] == "fail" and r.get("output"):
                print(f"         {r['output'][:300]}")
            if r["status"] == "fail" and r.get("findings"):
                for f in r["findings"]:
                    print(f"         {f}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
