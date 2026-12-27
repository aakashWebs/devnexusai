"""CLI: Validate OKF v0.3 concept documents."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from devnexus.okf import validate_knowledge  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate OKF v0.3 knowledge files.")
    parser.add_argument("--root", default="knowledge", help="Knowledge directory relative to repo root.")
    parser.add_argument("--json", action="store_true", help="Emit JSON output.")
    parser.add_argument("--strict", action="store_true", help="Fail if any warnings are found.")
    args = parser.parse_args()

    target = Path(args.root)
    if not target.is_absolute():
        target = ROOT / target
    result = validate_knowledge(target, strict=args.strict)

    if args.json:
        print(json.dumps(result, indent=2))
    else:
        status = "PASS" if result["ok"] else "FAIL"
        print(
            f"OKF validation: {status} "
            f"(files={result['total_files']}, concepts={result['concept_count']}, "
            f"errors={result['error_count']}, warnings={result['warning_count']})"
        )
        for err in result["errors"]:
            print(f"  ERROR {err['path']}: {err['message']}")
        for warn in result["warnings"]:
            print(f"  WARN  {warn['path']}: {warn['message']}")
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
