"""CLI: Retrieve ranked OKF knowledge documents."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from devnexus.okf import retrieve_knowledge  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Retrieve relevant OKF knowledge docs.")
    parser.add_argument("query", help="Search query.")
    parser.add_argument("--domain", action="append", default=None, help="Filter/boost domain.")
    parser.add_argument("--limit", type=int, default=5, help="Max results.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    args = parser.parse_args()

    results = retrieve_knowledge(ROOT / "knowledge", args.query, domains=args.domain, limit=args.limit)
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        if not results:
            print("No matching knowledge documents.")
        for r in results:
            print(f"[{r['score']}] {r['path']} ({r['type']}, {r['status']}) - {r['title']}")
            for w in r["warnings"]:
                print(f"    WARN: {w}")
            if r.get("conflict_note"):
                print(f"    CONFLICT: {r['conflict_note']}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
