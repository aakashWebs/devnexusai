"""PreToolUse permission guard enforcing ai-config/permissions.yaml across IDEs."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from devnexus.adapters import format_hook_decision, normalize_hook_payload  # noqa: E402
from devnexus.guard import evaluate_tool_call, load_policy  # noqa: E402

VALID_FORMATS = {"antigravity", "cline", "claude-code"}


def _parse_format(argv: list[str]) -> str:
    fmt = "antigravity"
    for idx, arg in enumerate(argv):
        if arg == "--format" and idx + 1 < len(argv):
            fmt = argv[idx + 1]
        elif arg.startswith("--format="):
            fmt = arg.split("=", 1)[1]
    return fmt


def main() -> int:
    # Always exit 0 with valid JSON per hook contracts (never argparse exit 2).
    fmt = _parse_format(sys.argv[1:])
    if fmt not in VALID_FORMATS:
        sys.stdout.write(json.dumps({"decision": "deny", "reason": f"Unsupported hook format: {fmt}"}))
        return 0
    try:
        raw = sys.stdin.read()
        payload = json.loads(raw) if raw.strip() else {}
        normalized = normalize_hook_payload(payload, fmt=fmt)
        policy = load_policy(ROOT / "ai-config" / "permissions.yaml")
        decision = evaluate_tool_call(normalized, policy)
    except Exception as exc:  # fail closed on guard or policy error
        decision = {"decision": "deny", "reason": f"Permission guard error: {exc}"}
    sys.stdout.write(json.dumps(format_hook_decision(decision, fmt=fmt)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
