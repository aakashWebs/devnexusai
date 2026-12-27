"""CLI: Detect IDEs, print capability matrix, sync native configs, and probe integrations."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from devnexus.adapters import capability_matrix, detect_ide, load_manifests, sync_adapter  # noqa: E402
from devnexus.integrations import probe_all_integrations  # noqa: E402


def main() -> int:
    parser = argparse.ArgumentParser(description="DevNexusAI IDE adapter and capability CLI.")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_det = sub.add_parser("detect", help="Detect installed IDEs.")
    p_det.add_argument("--json", action="store_true")

    p_mat = sub.add_parser("matrix", help="Print IDE capability matrix.")
    p_mat.add_argument("--json", action="store_true")

    p_int = sub.add_parser("integrations", help="Probe vendor-neutral integrations.")
    p_int.add_argument("--json", action="store_true")

    p_sync = sub.add_parser("sync", help="Generate native IDE config files from centralized core.")
    p_sync.add_argument("--ide", required=True, help="Adapter id or 'all'.")
    p_sync.add_argument("--target", default=".", help="Target directory (defaults to repo root).")
    p_sync.add_argument("--dry-run", action="store_true")
    p_sync.add_argument("--force", action="store_true", help="Overwrite non-generated existing files.")
    p_sync.add_argument("--json", action="store_true")

    args = parser.parse_args()

    if args.cmd == "detect":
        rows = [detect_ide(m) for m in load_manifests(ROOT).values()]
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            for r in rows:
                print(f"{r['id']:12} detected={str(r['detected']):5} status={r['runtime_status']}")
        return 0

    if args.cmd == "matrix":
        rows = capability_matrix(ROOT)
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

    if args.cmd == "integrations":
        rows = probe_all_integrations(ROOT)
        if args.json:
            print(json.dumps(rows, indent=2))
        else:
            for r in rows:
                print(f"{r['name']:12} status={r['status']}")
        return 0

    manifests = load_manifests(ROOT)
    if args.ide != "all" and args.ide not in manifests:
        print(f"ERROR: unknown IDE adapter '{args.ide}' (expected 'all' or one of {sorted(manifests)})", file=sys.stderr)
        return 1
    ide_ids = list(manifests.keys()) if args.ide == "all" else [args.ide]
    target = Path(args.target)
    if not target.is_absolute():
        target = ROOT / target
    out: dict[str, list[str]] = {}
    try:
        for ide_id in ide_ids:
            out[ide_id] = sync_adapter(ide_id, ROOT, target, dry_run=args.dry_run, force=args.force)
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


if __name__ == "__main__":
    raise SystemExit(main())
