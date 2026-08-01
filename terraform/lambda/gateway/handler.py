"""Fake AI / MCP gateway — emits agent spans to CloudWatch for GRC learning."""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
import uuid
from datetime import datetime, timezone

import boto3

LOG_GROUP = os.environ["AGENT_LOG_GROUP"]
EVIDENCE_BUCKET = os.environ["EVIDENCE_BUCKET"]
LAB_MODE = os.environ.get("LAB_MODE", "broken")
logs = boto3.client("logs")
s3 = boto3.client("s3")

SECRET_RE = re.compile(r"sk-[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16}")


def _ensure_stream(stream: str) -> None:
    try:
        logs.create_log_stream(logGroupName=LOG_GROUP, logStreamName=stream)
    except logs.exceptions.ResourceAlreadyExistsException:
        pass


def _put_events(stream: str, events: list[dict]) -> None:
    _ensure_stream(stream)
    logs.put_log_events(
        logGroupName=LOG_GROUP,
        logStreamName=stream,
        logEvents=[
            {"timestamp": int(time.time() * 1000) + i, "message": json.dumps(e, separators=(",", ":"))}
            for i, e in enumerate(events)
        ],
    )


def _redact(value: str) -> str:
    return SECRET_RE.sub("[REDACTED_SECRET]", value)


def _build_spans(body: dict, compliant: bool) -> list[dict]:
    trace_id = body.get("trace_id") or str(uuid.uuid4())
    prompt = body.get("prompt", "Review control CC6.1")
    secret = body.get("secret", "sk-DEMOSECRETVALUE999")
    tool = body.get("tool", "fetch_aws_config")

    spans = [
        {
            "span_id": "s1",
            "parent_id": None,
            "kind": "agent",
            "name": body.get("agent_name", "lab_agent"),
            "trace_id": trace_id,
            "attributes": {"session": body.get("session", "lab")},
        },
        {
            "span_id": "s2",
            "parent_id": "s1",
            "kind": "llm",
            "name": body.get("model", "gpt-lab"),
            "trace_id": trace_id,
            "attributes": {
                "gen_ai.prompt": prompt if compliant else f"{prompt} key={secret}",
                "gen_ai.completion": "ok",
            },
        },
    ]

    if compliant or body.get("include_tool_span", True):
        tool_attrs = {
            "tool.name": tool,
            "tool.arg_hash": hashlib.sha256(tool.encode()).hexdigest()[:12],
        }
        if compliant:
            tool_attrs["authorization"] = "[REDACTED]"
        else:
            tool_attrs["authorization"] = f"Bearer {secret}"
        spans.append(
            {
                "span_id": "s3",
                "parent_id": "s1",
                "kind": "tool",
                "name": tool,
                "trace_id": trace_id,
                "attributes": tool_attrs,
            }
        )

    spans.append(
        {
            "span_id": "s4",
            "parent_id": "s1",
            "kind": "retrieval",
            "name": "policy_corpus",
            "trace_id": trace_id,
            "attributes": {"retrieval.source": "soc2", "retrieval.acl": "allow"},
        }
    )

    if compliant:
        for span in spans:
            attrs = span.get("attributes", {})
            for k, v in list(attrs.items()):
                if isinstance(v, str):
                    if k in {"gen_ai.prompt", "gen_ai.completion"} or "auth" in k.lower():
                        attrs[k] = _redact(v) if "auth" in k.lower() or SECRET_RE.search(v) else (
                            "[REDACTED]" if k.startswith("gen_ai.") else v
                        )
                    else:
                        attrs[k] = _redact(v)
            # Always redact prompts in compliant mode
            if "gen_ai.prompt" in attrs:
                attrs["gen_ai.prompt"] = "[REDACTED]"
            if "gen_ai.completion" in attrs:
                attrs["gen_ai.completion"] = "[REDACTED]"
    return spans


def handler(event, _context):
    compliant = LAB_MODE == "compliant"
    if isinstance(event.get("body"), str):
        try:
            body = json.loads(event["body"] or "{}")
        except json.JSONDecodeError:
            body = {}
    else:
        body = event if isinstance(event, dict) else {}

    # Allow request override for teaching scenarios
    scenario = body.get("scenario")
    if scenario == "missing_tool_span":
        body["include_tool_span"] = False
        compliant_effective = False
    elif scenario == "leaky_secret":
        compliant_effective = False
        body["include_tool_span"] = True
    elif scenario == "happy":
        compliant_effective = True
    else:
        compliant_effective = compliant

    # Meridian 7-hook governance (stub) — block before emitting spans if denied
    governance = None
    try:
        from meridian_hooks import govern_invocation

        governance = govern_invocation(body)
        if governance.get("enabled") and governance.get("allowed") is False:
            return {
                "statusCode": 403,
                "headers": {"content-type": "application/json"},
                "body": json.dumps({"ok": False, "blocked_by": "meridian", "governance": governance}),
            }
    except Exception as exc:  # noqa: BLE001
        governance = {"enabled": False, "error": str(exc)}

    spans = _build_spans(body, compliant_effective)
    stream = datetime.now(timezone.utc).strftime("%Y/%m/%d") + "/" + spans[0]["attributes"].get("session", "lab")
    _put_events(stream, spans)

    invocation = {
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "lab_mode": LAB_MODE,
        "scenario": scenario or ("compliant" if compliant_effective else "broken"),
        "trace_id": spans[0]["trace_id"],
        "span_kinds": sorted({s["kind"] for s in spans}),
        "span_count": len(spans),
        "meridian": governance,
    }
    key = f"agent-invocations/{invocation['collected_at']}_{invocation['trace_id']}.json"
    s3.put_object(
        Bucket=EVIDENCE_BUCKET,
        Key=key,
        Body=json.dumps(invocation, indent=2).encode(),
        ContentType="application/json",
    )

    return {
        "statusCode": 200,
        "headers": {"content-type": "application/json"},
        "body": json.dumps({"ok": True, "invocation": invocation, "s3_key": key}),
    }
