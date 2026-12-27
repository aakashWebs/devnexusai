"""PreToolUse permission guard aligned with ai-config/permissions.yaml."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import yaml

DEFAULT_SECRET_PATHS = [
    r"(^|[\\/])\.env(\..+)?$",
    r"(^|[\\/])\.envrc$",
    r"(^|[\\/])\.(netrc|npmrc|pypirc)$",
    r"\.(pem|key|ppk|p12|pfx)$",
    r"(^|[\\/])id_(rsa|ed25519|ecdsa|dsa)$",
    r"(^|[\\/])(credentials|secrets)\.(json|ya?ml)$",
    r"\.aws[\\/](credentials|config)$",
    r"\.kube[\\/]config$",
    r"\.docker[\\/]config\.json$",
]

FILE_TOOLS = {"read_file", "write_file", "edit_file"}
PATH_ARG_KEYS = ("path", "file_path", "targetfile", "absolutepath", "file", "filename")


def _pattern_list(policy: dict[str, Any], key: str, default: list[str]) -> list[str]:
    val = policy.get(key)
    if isinstance(val, list) and all(isinstance(p, str) and p for p in val):
        return val
    return list(default)


def load_policy(policy_path: Path) -> dict[str, Any]:
    if not policy_path.exists():
        raise FileNotFoundError(f"Missing permissions policy: {policy_path}")
    data = yaml.safe_load(policy_path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"Permissions policy must be a YAML mapping: {policy_path}")
    for key in ("secret_path_patterns", "command_deny_patterns", "command_ask_patterns"):
        if key in data and (not isinstance(data[key], list) or not all(isinstance(x, str) for x in data[key])):
            raise ValueError(f"Policy field '{key}' must be a list of strings")
    return data


def _normalize_target_path(raw: str) -> str:
    cleaned = raw.strip()
    # Strip NTFS alternate data streams (e.g. secret.pem::$DATA)
    if "::$" in cleaned:
        cleaned = cleaned.split("::$", 1)[0]
    cleaned = cleaned.rstrip(" .") if cleaned not in {".", ".."} else cleaned
    return cleaned


def _extract_path_args(args: dict[str, Any]) -> list[str]:
    out: list[str] = []
    for k, v in args.items():
        if k.lower() in PATH_ARG_KEYS and isinstance(v, str) and v.strip():
            raw = _normalize_target_path(v)
            out.append(raw)
            try:
                out.append(_normalize_target_path(str(Path(raw).resolve(strict=False))))
            except (OSError, ValueError):
                pass
    return out


def _match_any(patterns: list[str], text: str) -> str | None:
    for pat in patterns:
        if re.search(pat, text, flags=re.IGNORECASE):
            return pat
    return None


def evaluate_tool_call(payload: dict[str, Any], policy: dict[str, Any]) -> dict[str, str]:
    """Return strict Antigravity PreToolUse decision dict."""
    if not isinstance(policy, dict):
        return {"decision": "deny", "reason": "Invalid permission policy"}
    tool = payload.get("toolCall") or {}
    name = str(tool.get("name", ""))
    args = tool.get("args") or {}
    if not isinstance(args, dict):
        return {"decision": "deny", "reason": "Invalid tool arguments"}

    secret_patterns = _pattern_list(policy, "secret_path_patterns", DEFAULT_SECRET_PATHS)

    if name in FILE_TOOLS or (args and any(k.lower() in PATH_ARG_KEYS for k in args)):
        targets = _extract_path_args(args)
        for target in targets:
            hit = _match_any(secret_patterns, target)
            if hit:
                return {"decision": "deny", "reason": f"Blocked access to sensitive path matching {hit}"}
        if name in FILE_TOOLS:
            return {"decision": "allow", "reason": "Workspace file access permitted"}

    if name == "run_command":
        cmd = str(args.get("CommandLine", ""))
        deny_hit = _match_any(_pattern_list(policy, "command_deny_patterns", []), cmd)
        if deny_hit:
            return {"decision": "deny", "reason": f"Blocked prohibited command matching {deny_hit}"}
        ask_hit = _match_any(_pattern_list(policy, "command_ask_patterns", []), cmd)
        if ask_hit:
            return {"decision": "ask", "reason": f"Approval required for command matching {ask_hit}"}
        return {"decision": "allow", "reason": "Local command permitted"}

    return {"decision": "allow", "reason": "No matching restriction"}
