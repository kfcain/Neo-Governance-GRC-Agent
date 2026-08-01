"""Pull Hugging Face agent traces and govern them with the lab evidence harness.

Primary source (via Exa research): Exgentic/agent-llm-traces-v2 — OpenTelemetry
GenAI chat spans for 10k+ agent runs. Docs:
https://huggingface.co/datasets/Exgentic/agent-llm-traces-v2
https://huggingface.co/docs/hub/en/agent-traces

Usage:
  PYTHONPATH=. python3 -m practice.hf_traces pull --limit 3
  PYTHONPATH=. python3 -m practice.hf_traces govern --limit 3
  PYTHONPATH=. python3 -m practice.hf_traces govern --from-cache
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from practice.agent_tracer import (
    CONTROLS_DIR,
    EVIDENCE_DIR,
    Span,
    _flatten_bindings,
    _load_controls_json,
    evaluate,
    redact_spans,
    sha256_bytes,
    sha256_json,
)

ROOT = Path(__file__).resolve().parents[2]
HF_DIR = ROOT / "practice" / "hf_traces"
CACHE_DIR = HF_DIR / "cache"
SAMPLES_DIR = HF_DIR / "samples"
DEFAULT_REPO = "Exgentic/agent-llm-traces-v2"

# Extra OTel GenAI keys that must never land plaintext in evidence packs
OTEL_SENSITIVE_KEYS = {
    "gen_ai.input.messages",
    "gen_ai.output.messages",
    "gen_ai.system_instructions",
    "gen_ai.tool.definitions",
}

PASSWORDISH = re.compile(r"password|secret|credential|ssn|api[_-]?key", re.I)


def pull_rows(
    repo: str = DEFAULT_REPO,
    limit: int = 3,
    benchmark: str | None = None,
) -> list[dict[str, Any]]:
    from datasets import load_dataset

    ds = load_dataset(repo, split="train", streaming=True)
    rows: list[dict[str, Any]] = []
    for row in ds:
        if benchmark and row.get("benchmark") != benchmark:
            continue
        plain = {k: row[k] for k in row.keys()}
        spans = plain.get("spans")
        if hasattr(spans, "tolist"):
            spans = spans.tolist()
        plain["spans"] = list(spans or [])
        rows.append(plain)
        if len(rows) >= limit:
            break
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    path = CACHE_DIR / f"pull-{stamp}.json"
    path.write_text(json.dumps(rows, indent=2, default=str))
    (CACHE_DIR / "latest.json").write_text(json.dumps({"path": str(path), "repo": repo, "n": len(rows)}, indent=2))
    print(json.dumps({"pulled": len(rows), "repo": repo, "cache": str(path)}, indent=2))
    return rows


def load_cached() -> list[dict[str, Any]]:
    latest = CACHE_DIR / "latest.json"
    if not latest.exists():
        raise SystemExit("No cache. Run: python3 -m practice.hf_traces pull --limit 3")
    meta = json.loads(latest.read_text())
    return json.loads(Path(meta["path"]).read_text())


def _parse_jsonish(val: Any) -> Any:
    if not isinstance(val, str):
        return val
    try:
        return json.loads(val)
    except json.JSONDecodeError:
        # Some harnesses embed Python-repr args; keep raw for hashing
        return val


def normalize_session(row: dict[str, Any]) -> list[Span]:
    """Map HF OTel chat session → lab Span list (agent root + llm + inferred tools)."""
    session_id = str(row.get("session_id") or row.get("run_id") or "unknown")
    root_id = f"agent-{hashlib.sha256(session_id.encode()).hexdigest()[:12]}"
    spans: list[Span] = [
        Span(
            root_id,
            None,
            "agent",
            f"{row.get('harness', 'agent')}:{row.get('benchmark', 'unknown')}",
            {
                "session_id": session_id,
                "benchmark": row.get("benchmark"),
                "harness": row.get("harness"),
                "models": row.get("models"),
                "success": row.get("success"),
                "score": row.get("score"),
                "hf_repo": DEFAULT_REPO,
                "source": "huggingface",
            },
        )
    ]

    risky_tools: list[str] = []
    for i, raw in enumerate(row.get("spans") or []):
        attrs_in = dict(raw.get("attributes") or {})
        llm_id = str(raw.get("span_id") or f"llm-{i}")
        model = attrs_in.get("gen_ai.request.model") or attrs_in.get("gen_ai.response.model") or "unknown"
        # Keep messages for redaction pass (will be stripped to [REDACTED])
        llm_attrs = {
            "gen_ai.operation.name": attrs_in.get("gen_ai.operation.name"),
            "gen_ai.request.model": model,
            "gen_ai.provider.name": attrs_in.get("gen_ai.provider.name"),
            "gen_ai.usage.input_tokens": attrs_in.get("gen_ai.usage.input_tokens"),
            "gen_ai.usage.output_tokens": attrs_in.get("gen_ai.usage.output_tokens"),
            "gen_ai.input.messages": attrs_in.get("gen_ai.input.messages"),
            "gen_ai.output.messages": attrs_in.get("gen_ai.output.messages"),
            "gen_ai.system_instructions": attrs_in.get("gen_ai.system_instructions"),
            "gen_ai.prompt": attrs_in.get("gen_ai.input.messages"),  # alias for lab redaction rules
            "gen_ai.completion": attrs_in.get("gen_ai.output.messages"),
            "otel.status": (raw.get("status") or {}).get("code") if isinstance(raw.get("status"), dict) else raw.get("status"),
        }
        spans.append(Span(llm_id, root_id, "llm", str(model), llm_attrs))

        out_msgs = _parse_jsonish(attrs_in.get("gen_ai.output.messages"))
        if isinstance(out_msgs, list):
            for mi, msg in enumerate(out_msgs):
                if not isinstance(msg, dict):
                    continue
                for pi, part in enumerate(msg.get("parts") or []):
                    if not isinstance(part, dict) or part.get("type") != "tool_call":
                        continue
                    tname = str(part.get("name") or "unknown_tool")
                    args = part.get("arguments")
                    arg_s = args if isinstance(args, str) else json.dumps(args, default=str)
                    tool_id = f"tool-{llm_id}-{mi}-{pi}"
                    # Name-based risk only (arg text mentioning "credentials" is too noisy)
                    risky = bool(
                        PASSWORDISH.search(tname)
                        or tname.endswith("__login")
                        or "show_account_passwords" in tname
                        or "show_profile" in tname and "supervisor" in tname
                    )
                    if risky:
                        risky_tools.append(tname)
                    spans.append(
                        Span(
                            tool_id,
                            llm_id,
                            "tool",
                            tname,
                            {
                                "tool.name": tname,
                                "tool.call_id": part.get("id"),
                                "tool.arg_hash": hashlib.sha256((arg_s or "").encode()).hexdigest(),
                                "tool.args_preview_redacted": "[REDACTED_AT_NORMALIZE]",
                                "tool.risk_flag": "credential_adjacent" if risky else "standard",
                                "mcp_style": tname.startswith("mcp__"),
                            },
                        )
                    )

    # Mark missing retrieval explicitly for CCM (chat-only HF export often lacks it)
    spans[0].attributes["inferred_tools"] = sum(1 for s in spans if s.kind == "tool")
    spans[0].attributes["risky_tools"] = sorted(set(risky_tools))
    spans[0].attributes["note"] = (
        "HF agent-llm-traces-v2 is chat-filtered; tool spans inferred from "
        "gen_ai.output.messages tool_call parts. Retrieval spans usually absent."
    )
    return spans


def redact_otel_extra(redacted: list[dict[str, Any]], report: dict[str, Any]) -> list[dict[str, Any]]:
    """Second-pass redaction for OTel message keys the base harness may leave."""
    stripped = int(report.get("attributes_stripped", 0))
    rules = list(report.get("rules_fired", []))
    for span in redacted:
        attrs = span.get("attributes") or {}
        for key in list(attrs.keys()):
            if key in OTEL_SENSITIVE_KEYS and isinstance(attrs[key], str) and attrs[key] not in {"[REDACTED]", "[REDACTED_AT_NORMALIZE]"}:
                attrs[key] = "[REDACTED]"
                stripped += 1
                rules.append(f"{span['span_id']}:{key}:otel_message_blocklist")
        span["attributes"] = attrs
    report["attributes_stripped"] = stripped
    report["rules_fired"] = rules
    report["ruleset_version"] = "lab-redaction-1+otel-genai"
    return redacted


def govern_session(row: dict[str, Any]) -> Path:
    raw_spans = normalize_session(row)
    pre_kinds = sorted({s.kind for s in raw_spans})
    redacted, report = redact_spans(raw_spans)
    redacted = redact_otel_extra(redacted, report)

    controls = _load_controls_json()
    # Also apply an HF-specific behavioral finding control inline
    results = []
    for control in controls:
        if control["id"] == "CTRL-AI-REDACT-001":
            still_leaky = []
            for s in redacted:
                for k, v in (s.get("attributes") or {}).items():
                    if k in OTEL_SENSITIVE_KEYS and isinstance(v, str) and "[REDACTED" not in v:
                        still_leaky.append(f"{s['span_id']}.{k}")
                    if isinstance(v, str) and re.search(r"sk-[A-Za-z0-9]{10,}", v) and "[REDACTED" not in v:
                        still_leaky.append(f"{s['span_id']}.{k}")
            verdict = "pass" if report.get("attributes_stripped", 0) > 0 and not still_leaky else "fail"
            reasons = ["otel_redaction_effective"] if verdict == "pass" else ["otel_redaction_incomplete"]
            if still_leaky:
                reasons.append(f"post_redaction_leaks:{len(still_leaky)}")
            results.append(
                {
                    "control_id": control["id"],
                    "verdict": verdict,
                    "reasons": reasons,
                    "missing_span_kinds": [],
                    "plaintext_secret_findings": still_leaky,
                }
            )
        else:
            results.append(evaluate(redacted, report, control))

    # Behavioral governance: credential-adjacent MCP tools
    risky = raw_spans[0].attributes.get("risky_tools") or []
    results.append(
        {
            "control_id": "CTRL-AI-TOOL-RISK-001",
            "verdict": "fail" if risky else "pass",
            "reasons": [f"credential_adjacent_tools:{','.join(risky)}"] if risky else ["no_credential_adjacent_tools"],
            "missing_span_kinds": [],
            "plaintext_secret_findings": [],
            "note": "Lab finding: MCP tools that expose passwords/secrets require human gate + DLP",
        }
    )

    kinds = {s["kind"] for s in redacted}
    if "retrieval" not in kinds:
        # Keep TRACE control fail honest; add explanatory finding
        results.append(
            {
                "control_id": "CTRL-AI-TRACE-GAP-HF",
                "verdict": "fail",
                "reasons": ["hf_chat_only_export_missing_retrieval_spans"],
                "missing_span_kinds": ["retrieval"],
                "plaintext_secret_findings": [],
                "note": "Chat-filtered HF export cannot prove retrieval ACL decisions — require full OTel export in prod",
            }
        )

    overall = "pass" if all(r["verdict"] == "pass" for r in results if r["control_id"].startswith("CTRL-AI-TRACE-001") is False or True) else "fail"
    # overall fail if any fail
    overall = "pass" if all(r["verdict"] == "pass" for r in results) else "fail"

    session = str(row.get("session_id") or "session")
    safe_name = re.sub(r"[^a-zA-Z0-9_-]+", "_", session)[:48]
    collected_at = datetime.now(timezone.utc).isoformat()
    out_dir = EVIDENCE_DIR / f"hf-{safe_name}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    out_dir.mkdir(parents=True, exist_ok=True)

    artifacts = {
        "trace.json": redacted,
        "redaction_report.json": report,
        "pre_redaction_kinds.json": pre_kinds,
        "evaluation.json": results,
        "hf_metadata.json": {
            "repo": DEFAULT_REPO,
            "session_id": row.get("session_id"),
            "run_id": row.get("run_id"),
            "benchmark": row.get("benchmark"),
            "harness": row.get("harness"),
            "models": row.get("models"),
            "success": row.get("success"),
            "score": row.get("score"),
            "total_tokens": row.get("total_tokens"),
        },
    }
    artifact_meta = []
    for fname, obj in artifacts.items():
        raw = json.dumps(obj, indent=2, sort_keys=True, default=str).encode()
        (out_dir / fname).write_bytes(raw)
        artifact_meta.append({"name": fname, "sha256": sha256_bytes(raw)})

    # Bind TRACE/REDACT plus tool-risk to frameworks
    controls_for_bind = _load_controls_json()
    pack = {
        "pack_id": sha256_json({"session": session, "at": collected_at})[:16],
        "scenario": f"hf:{row.get('benchmark')}:{row.get('harness')}",
        "source": {"type": "huggingface", "repo": DEFAULT_REPO},
        "collected_at": collected_at,
        "control_ids": [r["control_id"] for r in results],
        "verdict": overall,
        "evaluations": results,
        "artifacts": artifact_meta,
        "bindings": _flatten_bindings(controls_for_bind)
        + [
            {
                "control_id": "CTRL-AI-TOOL-RISK-001",
                "framework": "NIST-AI-RMF",
                "refs": ["MANAGE-2.4", "GOVERN-1.2"],
            },
            {
                "control_id": "CTRL-AI-TOOL-RISK-001",
                "framework": "EU-AI-Act",
                "refs": ["Art.14"],
            },
        ],
        "custody": {
            "generator": "practice.hf_traces",
            "hash_chain": sha256_json(artifact_meta),
        },
        "governance_lessons": [
            "Protect: redact gen_ai.*.messages before evidence landing / Hub publish",
            "Trace: require agent+llm+tool+retrieval — chat-only exports fail coverage",
            "Govern: credential-adjacent MCP tools need allowlist + human approval",
        ],
    }
    pack_path = out_dir / "evidence_pack.json"
    pack_path.write_text(json.dumps(pack, indent=2, sort_keys=True))
    print(
        json.dumps(
            {
                "session": session,
                "benchmark": row.get("benchmark"),
                "verdict": overall,
                "kinds": sorted(pre_kinds),
                "risky_tools": risky,
                "pack": str(pack_path),
                "failed": [r["control_id"] for r in results if r["verdict"] != "pass"],
            },
            indent=2,
        )
    )
    return pack_path


def govern_many(rows: list[dict[str, Any]]) -> Path:
    packs = [govern_session(r) for r in rows]
    summary = {
        "ran_at": datetime.now(timezone.utc).isoformat(),
        "repo": DEFAULT_REPO,
        "n": len(packs),
        "packs": [str(p) for p in packs],
    }
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    path = SAMPLES_DIR / "govern_summary.json"
    path.write_text(json.dumps(summary, indent=2))
    print(json.dumps({"summary": str(path), **summary}, indent=2))
    return path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="HF agent traces → AI governance evidence")
    sub = parser.add_subparsers(dest="cmd", required=True)

    pull_p = sub.add_parser("pull", help="Stream rows from Hugging Face Hub")
    pull_p.add_argument("--repo", default=DEFAULT_REPO)
    pull_p.add_argument("--limit", type=int, default=3)
    pull_p.add_argument("--benchmark", default=None)

    gov_p = sub.add_parser("govern", help="Normalize + redact + evaluate + evidence packs")
    gov_p.add_argument("--limit", type=int, default=3)
    gov_p.add_argument("--repo", default=DEFAULT_REPO)
    gov_p.add_argument("--benchmark", default=None)
    gov_p.add_argument("--from-cache", action="store_true")

    sub.add_parser("show-cache", help="Print latest pull cache path")

    args = parser.parse_args(argv)
    if args.cmd == "pull":
        pull_rows(repo=args.repo, limit=args.limit, benchmark=args.benchmark)
    elif args.cmd == "govern":
        rows = load_cached() if args.from_cache else pull_rows(repo=args.repo, limit=args.limit, benchmark=args.benchmark)
        if args.from_cache and args.limit:
            rows = rows[: args.limit]
        govern_many(rows)
    elif args.cmd == "show-cache":
        latest = CACHE_DIR / "latest.json"
        print(latest.read_text() if latest.exists() else "no cache")


if __name__ == "__main__":
    main()
