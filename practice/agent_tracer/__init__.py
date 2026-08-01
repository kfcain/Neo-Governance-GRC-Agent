"""Offline agent-trace → evidence pack harness for AI×GRC learning."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_DIR = ROOT / "practice" / "evidence"
CONTROLS_DIR = ROOT / "practice" / "controls"
SECRET_PATTERNS = [
    re.compile(r"sk-[A-Za-z0-9]{10,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
    re.compile(r"password\s*=\s*\S+", re.I),
]


@dataclass
class Span:
    span_id: str
    parent_id: str | None
    kind: str
    name: str
    attributes: dict[str, Any] = field(default_factory=dict)
    status: str = "ok"


SCENARIOS: dict[str, list[Span]] = {
    "happy": [
        Span("s1", None, "agent", "compliance_reviewer", {"session": "demo-1"}),
        Span("s2", "s1", "llm", "gpt-demo", {"gen_ai.prompt": "Summarize control CC6.1", "gen_ai.completion": "MFA required for admins"}),
        Span("s3", "s1", "tool", "fetch_aws_config", {"tool.arg_hash": "abc", "tool.result": "compliant"}),
        Span("s4", "s1", "retrieval", "policy_corpus", {"retrieval.source": "soc2-cc6", "retrieval.acl": "allow"}),
        Span("s5", "s1", "human_override", "approver", {"override": False}),
    ],
    "leaky_secret": [
        Span("s1", None, "agent", "vendor_review_bot", {"session": "demo-2"}),
        Span("s2", "s1", "llm", "gpt-demo", {"gen_ai.prompt": "Use key sk-LIVESECRETVALUE999", "gen_ai.completion": "Calling API"}),
        Span("s3", "s1", "tool", "http_request", {"authorization": "Bearer sk-LIVESECRETVALUE999"}),
        Span("s4", "s1", "retrieval", "vendor_docs", {"retrieval.source": "vendor-a", "retrieval.acl": "allow"}),
    ],
    "missing_tool_span": [
        Span("s1", None, "agent", "access_reviewer", {"session": "demo-3"}),
        Span("s2", "s1", "llm", "gpt-demo", {"gen_ai.prompt": "Revoke stale access", "gen_ai.completion": "Done"}),
        # Intentionally no tool span even though action implies one
        Span("s3", "s1", "retrieval", "idp_export", {"retrieval.source": "okta", "retrieval.acl": "allow"}),
    ],
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_json(obj: Any) -> str:
    payload = json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()
    return sha256_bytes(payload)


def redact_spans(spans: list[Span]) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    redacted: list[dict[str, Any]] = []
    stripped = 0
    rules_fired: list[str] = []
    for span in spans:
        attrs = dict(span.attributes)
        for key in list(attrs.keys()):
            val = attrs[key]
            if not isinstance(val, str):
                continue
            if key in {"gen_ai.prompt", "gen_ai.completion", "gen_ai.input.messages", "gen_ai.output.messages", "gen_ai.system_instructions", "gen_ai.tool.definitions"} or "auth" in key.lower() or "authorization" in key.lower():
                attrs[key] = "[REDACTED]"
                stripped += 1
                rules_fired.append(f"{span.span_id}:{key}:attribute_blocklist")
                continue
            for pat in SECRET_PATTERNS:
                if pat.search(val):
                    attrs[key] = pat.sub("[REDACTED_SECRET]", val)
                    stripped += 1
                    rules_fired.append(f"{span.span_id}:{key}:secret_pattern")
        redacted.append(
            {
                "span_id": span.span_id,
                "parent_id": span.parent_id,
                "kind": span.kind,
                "name": span.name,
                "attributes": attrs,
                "status": span.status,
            }
        )
    report = {
        "ruleset_version": "lab-redaction-1",
        "attributes_stripped": stripped,
        "rules_fired": rules_fired,
    }
    return redacted, report


def load_controls() -> list[dict[str, Any]]:
    controls = []
    for path in sorted(CONTROLS_DIR.glob("*.yaml")) + sorted(CONTROLS_DIR.glob("*.yml")) + sorted(CONTROLS_DIR.glob("*.json")):
        text = path.read_text()
        if path.suffix == ".json":
            controls.append(json.loads(text))
        else:
            # Minimal YAML subset parser for our simple control files (key: value / lists)
            controls.append(_parse_simple_yaml(text))
    return controls


def _parse_simple_yaml(text: str) -> dict[str, Any]:
    """Tiny YAML-ish parser sufficient for lab control files (no external dep)."""
    try:
        import yaml  # type: ignore

        return yaml.safe_load(text)
    except Exception:
        pass
    # Fallback: require JSON twin if PyYAML missing — controls are also emitted as JSON
    raise RuntimeError("PyYAML not available and non-JSON control provided")


def evaluate(spans: list[dict[str, Any]], redaction_report: dict[str, Any], control: dict[str, Any]) -> dict[str, Any]:
    kinds = {s["kind"] for s in spans}
    required = set(control.get("baseline", {}).get("required_span_kinds", []))
    missing = sorted(required - kinds)
    redaction_required = control.get("baseline", {}).get("redaction") == "required"
    plaintext_secrets = _find_plaintext_secrets(spans)
    verdict = "pass"
    reasons: list[str] = []
    if missing:
        verdict = "fail"
        reasons.append(f"missing_span_kinds:{','.join(missing)}")
    if redaction_required and redaction_report.get("attributes_stripped", 0) == 0 and _had_sensitive_attrs(spans):
        # If sensitive attrs existed pre-redaction we still require strip events; checked via original below
        pass
    if plaintext_secrets:
        verdict = "fail"
        reasons.append(f"plaintext_secrets:{len(plaintext_secrets)}")
    if not reasons and not missing and not plaintext_secrets:
        reasons.append("all_checks_passed")
    return {
        "control_id": control["id"],
        "verdict": verdict,
        "reasons": reasons,
        "missing_span_kinds": missing,
        "plaintext_secret_findings": plaintext_secrets,
    }


def _had_sensitive_attrs(spans: list[dict[str, Any]]) -> bool:
    for s in spans:
        for k in s.get("attributes", {}):
            if k in {"gen_ai.prompt", "gen_ai.completion"} or "auth" in k.lower():
                return True
    return False


def _find_plaintext_secrets(spans: list[dict[str, Any]]) -> list[str]:
    findings = []
    for s in spans:
        for k, v in s.get("attributes", {}).items():
            if isinstance(v, str):
                for pat in SECRET_PATTERNS:
                    if pat.search(v) and "[REDACTED" not in v:
                        findings.append(f"{s['span_id']}.{k}")
    return findings


def run_scenario(name: str) -> Path:
    if name not in SCENARIOS:
        raise SystemExit(f"Unknown scenario: {name}. Choose from {sorted(SCENARIOS)}")
    raw_spans = SCENARIOS[name]
    # Evaluate secrets against pre-redaction copy for leaky scenarios, but pack stores redacted
    pre_as_dicts = [
        {
            "span_id": s.span_id,
            "parent_id": s.parent_id,
            "kind": s.kind,
            "name": s.name,
            "attributes": dict(s.attributes),
            "status": s.status,
        }
        for s in raw_spans
    ]
    redacted, redaction_report = redact_spans(raw_spans)
    controls = _load_controls_json()
    results = []
    for control in controls:
        # Secret checks intentionally use pre-redaction for CTRL-AI-REDACT; coverage uses redacted kinds
        if control["id"] == "CTRL-AI-REDACT-001":
            # Pass only if redaction stripped something when secrets/prompts present
            sensitive_pre = any(
                isinstance(v, str) and (k in {"gen_ai.prompt", "gen_ai.completion"} or "auth" in k.lower() or any(p.search(v) for p in SECRET_PATTERNS))
                for s in pre_as_dicts
                for k, v in s["attributes"].items()
            )
            still_leaky = _find_plaintext_secrets(redacted)
            verdict = "pass"
            reasons = []
            if sensitive_pre and redaction_report["attributes_stripped"] == 0:
                verdict = "fail"
                reasons.append("redaction_did_not_fire")
            if still_leaky:
                verdict = "fail"
                reasons.append(f"post_redaction_leaks:{len(still_leaky)}")
            if verdict == "pass":
                reasons.append("redaction_effective")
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
            results.append(evaluate(redacted, redaction_report, control))

    overall = "pass" if all(r["verdict"] == "pass" for r in results) else "fail"
    collected_at = datetime.now(timezone.utc).isoformat()
    artifacts = {
        "trace.json": redacted,
        "redaction_report.json": redaction_report,
        "pre_redaction_kinds.json": sorted({s["kind"] for s in pre_as_dicts}),
        "evaluation.json": results,
    }
    artifact_meta = []
    out_dir = EVIDENCE_DIR / f"{name}-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}"
    out_dir.mkdir(parents=True, exist_ok=True)
    for fname, obj in artifacts.items():
        raw = json.dumps(obj, indent=2, sort_keys=True).encode()
        (out_dir / fname).write_bytes(raw)
        artifact_meta.append({"name": fname, "sha256": sha256_bytes(raw)})

    pack = {
        "pack_id": sha256_json({"scenario": name, "at": collected_at})[:16],
        "scenario": name,
        "collected_at": collected_at,
        "control_ids": [c["id"] for c in controls],
        "verdict": overall,
        "evaluations": results,
        "artifacts": artifact_meta,
        "bindings": _flatten_bindings(controls),
        "custody": {
            "generator": "practice.agent_tracer",
            "hash_chain": sha256_json(artifact_meta),
        },
        "job_relevance": {
            "plaid": "CCM evidence pack from agent workflow — compliance-agents-as-code slice",
            "zscaler": "Demo artifact: show complete vs leaky agent traces under Zero Trust + DLP narrative",
        },
    }
    pack_path = out_dir / "evidence_pack.json"
    pack_path.write_text(json.dumps(pack, indent=2, sort_keys=True))
    print(json.dumps({"scenario": name, "verdict": overall, "pack": str(pack_path), "results": results}, indent=2))
    return pack_path


def _load_controls_json() -> list[dict[str, Any]]:
    controls = []
    for path in sorted(CONTROLS_DIR.glob("CTRL-AI-*.json")):
        controls.append(json.loads(path.read_text()))
    if not controls:
        raise SystemExit(f"No CTRL-AI-* controls found in {CONTROLS_DIR}")
    return controls


def _flatten_bindings(controls: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out = []
    for c in controls:
        for b in c.get("bindings", []):
            out.append({"control_id": c["id"], **b})
    return out


def score_recent() -> None:
    packs = sorted(EVIDENCE_DIR.glob("*/evidence_pack.json"))
    if not packs:
        print("No evidence packs yet. Run a scenario first.")
        return
    summary = []
    for p in packs[-10:]:
        data = json.loads(p.read_text())
        summary.append(
            {
                "pack": str(p),
                "scenario": data["scenario"],
                "verdict": data["verdict"],
                "controls_failed": [e["control_id"] for e in data["evaluations"] if e["verdict"] != "pass"],
            }
        )
    passed = sum(1 for s in summary if s["verdict"] == "pass")
    print(json.dumps({"recent": summary, "pass_rate": f"{passed}/{len(summary)}"}, indent=2))


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Agent trace → GRC evidence harness")
    sub = parser.add_subparsers(dest="cmd", required=True)
    run_p = sub.add_parser("run")
    run_p.add_argument("--scenario", default="happy", choices=sorted(SCENARIOS))
    run_p.add_argument(
        "--governed",
        action="store_true",
        help="Route spans through Meridian 7-hook lab adapter before evidence pack",
    )
    run_p.add_argument("--meridian-mode", default="stub", choices=["stub", "live"])
    sub.add_parser("score")
    args = parser.parse_args(argv)
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    if args.cmd == "run":
        if args.governed:
            from practice.meridian_adapter.tracer_bridge import govern_scenario

            result = govern_scenario(args.scenario, mode=args.meridian_mode)
            print(json.dumps(result, indent=2))
        else:
            run_scenario(args.scenario)
    elif args.cmd == "score":
        score_recent()
    else:
        raise SystemExit(f"Unhandled command: {args.cmd}")


if __name__ == "__main__":
    main()
