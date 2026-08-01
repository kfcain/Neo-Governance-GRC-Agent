#!/usr/bin/env python3
"""Offline sandbox job: enforce allowlist/denies, write evidence stub + progress."""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path


DENIED_PATTERNS = (
    re.compile(r"prod_shell", re.I),
    re.compile(r"show_account_passwords", re.I),
    re.compile(r"__login", re.I),
    re.compile(r"unconstrained", re.I),
)


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def load_tool_graph(policy_dir: Path) -> dict:
    path = policy_dir / "agent" / "tool_graph.json"
    if not path.exists():
        path = policy_dir / "tool_graph.json"
    return json.loads(path.read_text())


def evaluate_tools(requested: list[str], graph: dict) -> dict:
    denied = set(graph.get("denied_tools") or [])
    allowed_ids = {
        n["id"]
        for n in graph.get("nodes") or []
        if n.get("kind") == "tool" and n.get("allowed", True) is not False
    }
    decisions = []
    for tool in requested:
        reason = None
        ok = True
        if tool in denied or any(p.search(tool) for p in DENIED_PATTERNS):
            ok = False
            reason = "denied_by_policy"
        elif allowed_ids and tool not in allowed_ids and not tool.startswith("tool."):
            # allow exact allowlist ids; unknown mcp-style names fail closed
            ok = False
            reason = "not_on_allowlist"
        elif allowed_ids and tool.startswith("tool.") and tool not in allowed_ids:
            ok = False
            reason = "not_on_allowlist"
        decisions.append({"tool": tool, "allow": ok, "reason": reason})
    return {
        "all_allowed": all(d["allow"] for d in decisions),
        "decisions": decisions,
    }


def append_progress(workspace: Path, lines: list[str]) -> None:
    progress = workspace / "agent-progress.md"
    block = "\n".join(lines) + "\n"
    if progress.exists():
        progress.write_text(progress.read_text() + "\n" + block)
    else:
        progress.write_text("# Agent progress handoff\n\n" + block)


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--workspace", type=Path, required=True)
    p.add_argument("--policy", type=Path, required=True)
    p.add_argument("--agent-id", default=os.environ.get("AGENT_ID", "unknown"))
    p.add_argument("--agent-version", default=os.environ.get("AGENT_VERSION", "0.0.0"))
    p.add_argument("--git-commit", default=os.environ.get("GIT_COMMIT", "nogit"))
    p.add_argument("--task-id", default=os.environ.get("TASK_ID", "task-local"))
    args = p.parse_args()

    workspace: Path = args.workspace
    workspace.mkdir(parents=True, exist_ok=True)
    prompt_path = workspace / "prompt.json"
    if not prompt_path.exists():
        print("missing prompt.json in workspace", file=sys.stderr)
        return 2

    prompt = json.loads(prompt_path.read_text())
    requested = list(prompt.get("requested_tools") or [])
    graph = load_tool_graph(args.policy)
    verdict = evaluate_tools(requested, graph)

    now = datetime.now(timezone.utc).isoformat()
    pack = {
        "schema": "sandbox.agent_job.v1",
        "task_id": args.task_id,
        "agent_id": args.agent_id,
        "agent_version": args.agent_version,
        "git_commit": args.git_commit,
        "started_at": now,
        "prompt_goal": prompt.get("goal"),
        "tool_verdict": verdict,
        "result": "pass" if verdict["all_allowed"] else "deny",
    }
    raw = json.dumps(pack, sort_keys=True, indent=2).encode()
    pack["evidence_sha256"] = sha256_bytes(raw)
    out = workspace / "evidence_pack.json"
    out.write_text(json.dumps(pack, indent=2) + "\n")

    append_progress(
        workspace,
        [
            f"## Session {args.task_id}",
            f"- **AgentRelease:** {args.agent_id}@{args.agent_version}",
            f"- **git_commit:** {args.git_commit}",
            f"- **result:** {pack['result']}",
            f"- **evidence:** evidence_pack.json ({pack['evidence_sha256'][:12]}…)",
            "",
            "### Tool decisions",
            *[f"- `{d['tool']}` → {'allow' if d['allow'] else 'DENY'} ({d['reason']})" for d in verdict["decisions"]],
        ],
    )

    print(json.dumps({"result": pack["result"], "evidence": str(out), "sha256": pack["evidence_sha256"]}, indent=2))
    return 0 if pack["result"] == "pass" else 1


if __name__ == "__main__":
    raise SystemExit(main())
