#!/usr/bin/env python3
"""Offline unit checks for Lambda handlers (no AWS required)."""

from __future__ import annotations

import importlib.util
import json
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
GATEWAY = ROOT / "terraform/lambda/gateway/handler.py"


class FakeLogs:
    def __init__(self):
        self.events = []
        self.exceptions = types.SimpleNamespace(
            ResourceAlreadyExistsException=type("RAE", (Exception,), {})
        )

    def create_log_stream(self, **_kwargs):
        return {}

    def put_log_events(self, **kwargs):
        self.events.extend(kwargs["logEvents"])
        return {}


class FakeS3:
    def __init__(self):
        self.objects = {}

    def put_object(self, **kwargs):
        self.objects[kwargs["Key"]] = kwargs["Body"]
        return {}


def load_gateway(monkey_env: dict):
    # Minimal boto3 stub
    fake_boto3 = types.ModuleType("boto3")
    logs = FakeLogs()
    s3 = FakeS3()

    def client(name):
        if name == "logs":
            return logs
        if name == "s3":
            return s3
        raise AssertionError(name)

    fake_boto3.client = client
    sys.modules["boto3"] = fake_boto3

    import os

    for k, v in monkey_env.items():
        os.environ[k] = v

    spec = importlib.util.spec_from_file_location("gateway_handler", GATEWAY)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod, logs, s3


def main():
    mod, logs, s3 = load_gateway(
        {
            "AGENT_LOG_GROUP": "/lab/test",
            "EVIDENCE_BUCKET": "bucket",
            "LAB_MODE": "broken",
        }
    )
    out = json.loads(mod.handler({"body": json.dumps({"scenario": "missing_tool_span"})}, None)["body"])
    assert "tool" not in out["invocation"]["span_kinds"], out
    assert logs.events, "expected log events"
    assert s3.objects, "expected s3 object"

    mod2, logs2, _ = load_gateway(
        {
            "AGENT_LOG_GROUP": "/lab/test",
            "EVIDENCE_BUCKET": "bucket",
            "LAB_MODE": "compliant",
        }
    )
    out2 = json.loads(mod2.handler({"body": json.dumps({"scenario": "happy"})}, None)["body"])
    assert set(out2["invocation"]["span_kinds"]) >= {"agent", "llm", "tool", "retrieval"}
    joined = " ".join(e["message"] for e in logs2.events)
    assert "sk-" not in joined or "[REDACTED" in joined
    print(json.dumps({"ok": True, "broken_kinds": out["invocation"]["span_kinds"], "happy_kinds": out2["invocation"]["span_kinds"]}, indent=2))


if __name__ == "__main__":
    main()
