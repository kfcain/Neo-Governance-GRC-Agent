"""CCM evaluator — compare live AWS + agent log state to control baselines."""

from __future__ import annotations

import hashlib
import json
import os
import re
import time
from datetime import datetime, timezone

import boto3

EVIDENCE_BUCKET = os.environ["EVIDENCE_BUCKET"]
AGENT_LOG_GROUP = os.environ["AGENT_LOG_GROUP"]
FINDINGS_TABLE = os.environ["FINDINGS_TABLE"]
BASELINES_PARAM = os.environ["BASELINES_PARAM"]
TRAIL_NAME = os.environ.get("TRAIL_NAME", "")
GATEWAY_ROLE = os.environ.get("GATEWAY_ROLE_NAME", "")
RUNTIME_ROLE = os.environ.get("RUNTIME_ROLE_NAME", "")
ENABLE_TRAIL = os.environ.get("ENABLE_CLOUDTRAIL", "true").lower() == "true"
ALERT_TOPIC = os.environ.get("ALERT_TOPIC_ARN", "")
LAB_MODE = os.environ.get("LAB_MODE", "broken")

from botocore.exceptions import ClientError

s3 = boto3.client("s3")
logs = boto3.client("logs")
ddb = boto3.client("dynamodb")
ssm = boto3.client("ssm")
iam = boto3.client("iam")
cloudtrail = boto3.client("cloudtrail")
sns = boto3.client("sns")

SECRET_RE = re.compile(r"sk-[A-Za-z0-9]{10,}|AKIA[0-9A-Z]{16}")


def _sha(obj) -> str:
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def _load_baselines() -> dict:
    resp = ssm.get_parameter(Name=BASELINES_PARAM)
    return json.loads(resp["Parameter"]["Value"])


def check_s3_public() -> dict:
    try:
        cfg = s3.get_public_access_block(Bucket=EVIDENCE_BUCKET)["PublicAccessBlockConfiguration"]
        ok = all(
            [
                cfg.get("BlockPublicAcls"),
                cfg.get("BlockPublicPolicy"),
                cfg.get("IgnorePublicAcls"),
                cfg.get("RestrictPublicBuckets"),
            ]
        )
        return {"control_id": "CTRL-AWS-S3-PUBLIC-001", "verdict": "pass" if ok else "fail", "evidence": cfg}
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        return {
            "control_id": "CTRL-AWS-S3-PUBLIC-001",
            "verdict": "fail",
            "evidence": {"error": code or str(exc)},
        }


def check_s3_encryption() -> dict:
    try:
        enc = s3.get_bucket_encryption(Bucket=EVIDENCE_BUCKET)
        rules = enc.get("ServerSideEncryptionConfiguration", {}).get("Rules", [])
        ok = bool(rules)
        return {"control_id": "CTRL-AWS-S3-ENCRYPT-001", "verdict": "pass" if ok else "fail", "evidence": {"rules": len(rules)}}
    except ClientError as exc:
        code = exc.response.get("Error", {}).get("Code", "")
        return {"control_id": "CTRL-AWS-S3-ENCRYPT-001", "verdict": "fail", "evidence": {"error": code or str(exc)}}


def check_trail() -> dict:
    if not ENABLE_TRAIL:
        return {"control_id": "CTRL-AWS-TRAIL-001", "verdict": "pass", "evidence": {"skipped": True}}
    if not TRAIL_NAME:
        return {"control_id": "CTRL-AWS-TRAIL-001", "verdict": "fail", "evidence": {"error": "trail name empty"}}
    try:
        status = cloudtrail.get_trail_status(Name=TRAIL_NAME)
        ok = bool(status.get("IsLogging"))
        return {"control_id": "CTRL-AWS-TRAIL-001", "verdict": "pass" if ok else "fail", "evidence": {"IsLogging": ok}}
    except Exception as exc:  # noqa: BLE001
        return {"control_id": "CTRL-AWS-TRAIL-001", "verdict": "fail", "evidence": {"error": str(exc)}}


def check_iam_least_privilege() -> dict:
    role = RUNTIME_ROLE
    if not role:
        return {"control_id": "CTRL-AWS-IAM-LEASTPRIV-001", "verdict": "fail", "evidence": {"error": "no runtime role"}}
    try:
        attached = iam.list_attached_role_policies(RoleName=role)["AttachedPolicies"]
        admin = [p for p in attached if p["PolicyName"] == "AdministratorAccess"]
        return {
            "control_id": "CTRL-AWS-IAM-LEASTPRIV-001",
            "verdict": "fail" if admin else "pass",
            "evidence": {"attached": [p["PolicyName"] for p in attached]},
        }
    except Exception as exc:  # noqa: BLE001
        return {"control_id": "CTRL-AWS-IAM-LEASTPRIV-001", "verdict": "fail", "evidence": {"error": str(exc)}}


def _recent_log_messages(minutes: int = 1440) -> list[str]:
    start = int((time.time() - minutes * 60) * 1000)
    msgs: list[str] = []
    try:
        paginator = logs.get_paginator("filter_log_events")
        for page in paginator.paginate(logGroupName=AGENT_LOG_GROUP, startTime=start):
            for e in page.get("events", []):
                msgs.append(e.get("message", ""))
    except Exception:
        return msgs
    return msgs


def check_ai_trace_coverage() -> dict:
    msgs = _recent_log_messages()
    kinds = set()
    for m in msgs:
        try:
            obj = json.loads(m)
            if "kind" in obj:
                kinds.add(obj["kind"])
        except json.JSONDecodeError:
            continue
    required = {"agent", "llm", "tool", "retrieval"}
    missing = sorted(required - kinds)
    # If no logs yet, fail with inconclusive-ish message so learners invoke gateway first
    if not msgs:
        return {
            "control_id": "CTRL-AI-TRACE-001",
            "verdict": "fail",
            "evidence": {"error": "no agent spans yet — invoke gateway first", "kinds": []},
        }
    return {
        "control_id": "CTRL-AI-TRACE-001",
        "verdict": "pass" if not missing else "fail",
        "evidence": {"kinds": sorted(kinds), "missing": missing, "events": len(msgs)},
    }


def check_ai_redaction() -> dict:
    msgs = _recent_log_messages()
    leaks = []
    for m in msgs:
        if SECRET_RE.search(m) and "[REDACTED" not in m:
            leaks.append(m[:120])
    if not msgs:
        return {
            "control_id": "CTRL-AI-REDACT-001",
            "verdict": "fail",
            "evidence": {"error": "no agent spans yet — invoke gateway first"},
        }
    return {
        "control_id": "CTRL-AI-REDACT-001",
        "verdict": "pass" if not leaks else "fail",
        "evidence": {"leak_samples": leaks[:5], "events": len(msgs)},
    }


def handler(_event, _context):
    collected_at = datetime.now(timezone.utc).isoformat()
    baselines = _load_baselines()
    results = [
        check_s3_public(),
        check_s3_encryption(),
        check_trail(),
        check_iam_least_privilege(),
        check_ai_trace_coverage(),
        check_ai_redaction(),
    ]
    overall = "pass" if all(r["verdict"] == "pass" for r in results) else "fail"

    # Enrich with bindings from baselines when present
    controls_meta = baselines.get("controls", {})
    for r in results:
        meta = controls_meta.get(r["control_id"], {})
        r["title"] = meta.get("title", r["control_id"])
        r["bindings"] = meta.get("framework_bindings", [])

    pack = {
        "pack_id": _sha({"at": collected_at, "results": results})[:16],
        "collected_at": collected_at,
        "lab_mode": LAB_MODE,
        "verdict": overall,
        "evaluations": results,
        "generator": "ccm_evaluator",
        "custody": {"hash_chain": _sha(results)},
    }
    key = f"ccm-packs/{collected_at}_{pack['pack_id']}.json"
    body = json.dumps(pack, indent=2).encode()
    s3.put_object(Bucket=EVIDENCE_BUCKET, Key=key, Body=body, ContentType="application/json")

    expires = int(time.time()) + 14 * 24 * 3600
    for r in results:
        ddb.put_item(
            TableName=FINDINGS_TABLE,
            Item={
                "pk": {"S": r["control_id"]},
                "sk": {"S": collected_at},
                "verdict": {"S": r["verdict"]},
                "lab_mode": {"S": LAB_MODE},
                "pack_id": {"S": pack["pack_id"]},
                "evidence": {"S": json.dumps(r.get("evidence", {}))},
                "expires_at": {"N": str(expires)},
            },
        )

    if ALERT_TOPIC and overall == "fail":
        failed = [r["control_id"] for r in results if r["verdict"] != "pass"]
        sns.publish(
            TopicArn=ALERT_TOPIC,
            Subject=f"[ai-grc-lab] CCM {overall} ({LAB_MODE})",
            Message=json.dumps({"failed": failed, "pack_s3": key, "pack_id": pack["pack_id"]}, indent=2),
        )

    return {"ok": True, "verdict": overall, "pack_s3": key, "results": results}
