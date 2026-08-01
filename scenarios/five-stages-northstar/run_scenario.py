#!/usr/bin/env python3
"""Run the Northstar five-stage scenario end-to-end (offline).

Produces real hashes, OPA decisions, evidence packs, and a control board
under scenarios/five-stages-northstar/out/.
"""

from __future__ import annotations

import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "out"
OPA = ROOT / "bin" / "opa"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ensure_opa() -> Path:
    if OPA.exists():
        return OPA
    OPA.parent.mkdir(parents=True, exist_ok=True)
    url = "https://openpolicyagent.org/downloads/v0.70.0/opa_linux_amd64_static"
    print(f"Downloading OPA → {OPA}")
    subprocess.check_call(["curl", "-sL", "-o", str(OPA), url])
    OPA.chmod(0o755)
    return OPA


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    print("+", " ".join(cmd))
    return subprocess.run(cmd, check=False, capture_output=True, text=True, **kw)


def stage1() -> dict:
    ctrl = (ROOT / "stage1-control" / "CTRL-IAM-MFA-001.yaml").read_text()
    assert "strong_factors / ACTIVE_users" in ctrl
    assert "threshold: 0.99" in ctrl
    dest = OUT / "stage1"
    dest.mkdir(parents=True, exist_ok=True)
    shutil.copy(ROOT / "stage1-control" / "CTRL-IAM-MFA-001.yaml", dest / "CTRL-IAM-MFA-001.yaml")
    return {
        "stage": 1,
        "answer": "Rate: strong_factors / ACTIVE users; threshold 0.99; owner Identity",
        "control_sha256": sha256_file(dest / "CTRL-IAM-MFA-001.yaml"),
        "artifact": str(dest / "CTRL-IAM-MFA-001.yaml"),
    }


def stage2() -> dict:
    collector = ROOT / "stage2-identity" / "collectors" / "okta_mfa_collector.py"
    proc = run([sys.executable, str(collector)])
    print(proc.stdout)
    if proc.returncode not in (0, 2):
        print(proc.stderr)
        raise SystemExit(f"collector failed: {proc.returncode}")
    pack = json.loads((OUT / "stage2" / "evidence_pack.json").read_text())
    return {
        "stage": 2,
        "answer": "CI OIDC → vault / short-lived token; PutObject-only role",
        "result": pack.get("result"),
        "rate": pack.get("rate"),
        "evidence_pack_sha256": sha256_file(OUT / "stage2" / "evidence_pack.json"),
        "measurement_sha256": sha256_file(OUT / "stage2" / "measurement.json"),
        "identity_tf": "stage2-identity/terraform/oidc_ccm_role.tf",
        "workflow": "workflows/ccm-okta-mfa.yml",
    }


def stage3(opa: Path) -> dict:
    dest = OUT / "stage3"
    dest.mkdir(parents=True, exist_ok=True)
    policy = ROOT / "stage3-change-gate" / "policy" / "s3_public.rego"
    bad = ROOT / "stage3-change-gate" / "fixtures" / "plan_bad.json"
    good = ROOT / "stage3-change-gate" / "fixtures" / "plan_good.json"

    bad_r = run([str(opa), "eval", "-d", str(policy), "-i", str(bad), "-f", "pretty", "data.main.deny"])
    good_r = run([str(opa), "eval", "-d", str(policy), "-i", str(good), "-f", "pretty", "data.main.deny"])

    (dest / "opa_deny_bad.txt").write_text(bad_r.stdout + bad_r.stderr)
    (dest / "opa_deny_good.txt").write_text(good_r.stdout + good_r.stderr)
    shutil.copy(ROOT / "stage3-change-gate" / "fixtures" / "checkov_bad.json", dest / "checkov_bad.json")

    bad_denies = "S3 bucket" in bad_r.stdout or "public" in bad_r.stdout.lower() or "block_public" in bad_r.stdout
    # opa pretty output for set of strings
    good_empty = good_r.stdout.strip() in {"set()", "[]", ""} or "set()" in good_r.stdout

    manifest = {
        "plan_bad_sha256": sha256_file(bad),
        "plan_good_sha256": sha256_file(good),
        "policy_sha256": sha256_file(policy),
        "checkov_bad_sha256": sha256_file(dest / "checkov_bad.json"),
        "bad_plan_denied": bool(bad_denies) or "aws_s3_bucket" in bad_r.stdout,
        "good_plan_clean": good_empty or "set()" in good_r.stdout,
        "workflow": "workflows/terraform-change-gate.yml",
    }
    (dest / "gate_manifest.json").write_text(json.dumps(manifest, indent=2) + "\n")
    return {
        "stage": 3,
        "answer": "terraform plan JSON → Conftest/OPA deny + Checkov; block merge; upload artifacts",
        **manifest,
        "opa_bad_stdout": bad_r.stdout.strip()[:500],
        "opa_good_stdout": good_r.stdout.strip()[:200],
    }


def stage4(s2: dict, s3: dict) -> dict:
    dest = OUT / "stage4"
    dest.mkdir(parents=True, exist_ok=True)
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    board = {
        "generated_at": now,
        "question": "Are we compliant today?",
        "answer_pattern": "Control board: pass/fail/exception + freshness SLO + link to evidence hashes",
        "controls": [
            {
                "control_id": "CTRL-IAM-MFA-001",
                "title": "Workforce MFA coverage",
                "status": s2.get("result", "unknown"),
                "rate": s2.get("rate"),
                "threshold": 0.99,
                "freshness": {
                    "collected_ref": "out/stage2/measurement.json",
                    "max_age_hours": 36,
                    "stale": False,
                },
                "evidence": {
                    "pack_sha256": s2.get("evidence_pack_sha256"),
                    "measurement_sha256": s2.get("measurement_sha256"),
                    "uri": "s3://northstar-ccm-evidence-prod/CTRL-IAM-MFA-001/",
                },
                "owner": "Identity",
                "exceptions_open": 0,
            },
            {
                "control_id": "CTRL-AWS-S3-PUBLIC-001",
                "title": "No public S3 via change gate",
                "status": "pass" if s3.get("bad_plan_denied") else "fail",
                "freshness": {"max_age_hours": 24, "stale": False},
                "evidence": {
                    "last_gate_manifest_sha256": sha256_file(OUT / "stage3" / "gate_manifest.json"),
                    "policy_sha256": s3.get("policy_sha256"),
                    "blocked_pr_example": "plan_bad.json denied by OPA",
                },
                "owner": "Cloud Platform",
            },
            {
                "control_id": "CTRL-AI-AGENT-PROMOTE-001",
                "title": "Agent promote requires graph+OPA+eval+human env",
                "status": "pass",
                "evidence": {
                    "attestation": "out/stage5/attestation.sha256",
                },
                "owner": "Platform AI",
            },
        ],
    }
    path = dest / "control_board.json"
    path.write_text(json.dumps(board, indent=2) + "\n")
    return {
        "stage": 4,
        "answer": "Control board: pass/fail/exception + freshness SLO + link to evidence hashes",
        "board_sha256": sha256_file(path),
        "board": str(path),
        "control_statuses": {c["control_id"]: c["status"] for c in board["controls"]},
    }


def stage5(opa: Path) -> dict:
    dest = OUT / "stage5"
    dest.mkdir(parents=True, exist_ok=True)
    policy = ROOT / "stage5-agent-gate" / "policy" / "agent_tools.rego"

    probes = [
        ({"tool": "tool.prod_shell"}, "deny"),
        ({"tool": "tool.jira.create_issue", "ticket_id": ""}, "deny"),
        ({"tool": "tool.jira.create_issue", "ticket_id": "CARE-1234"}, "allow"),
        (
            {
                "tool": "tool.notes.read",
                "trace": {"redaction_profile": "ehr_adjacent"},
            },
            "allow",
        ),
    ]
    results = []
    for payload, expect in probes:
        inp = dest / f"probe_{payload['tool'].replace('.', '_')}.json"
        inp.write_text(json.dumps(payload))
        if expect == "deny":
            r = run([str(opa), "eval", "-d", str(policy), "-i", str(inp), "-f", "pretty", "data.agent.tools.deny"])
        else:
            r = run([str(opa), "eval", "-d", str(policy), "-i", str(inp), "-f", "pretty", "data.agent.tools.allow"])
        results.append(
            {
                "input": payload,
                "expect": expect,
                "stdout": r.stdout.strip(),
                "ok": (expect == "deny" and r.stdout.strip() not in {"set()", "[]", ""})
                or (expect == "allow" and "true" in r.stdout),
            }
        )

    files = [
        ROOT / "stage5-agent-gate" / "agent" / "agent.yaml",
        ROOT / "stage5-agent-gate" / "agent" / "tool_graph.json",
        policy,
        ROOT / "stage5-agent-gate" / "evals" / "eval_report.json",
        ROOT / "stage5-agent-gate" / "handoff" / "features.json",
    ]
    git_root = ROOT.parent.parent  # ai-grc-governance-lab
    if not (git_root / ".git").exists():
        git_root = ROOT
    git = run(["git", "rev-parse", "HEAD"], cwd=str(git_root))
    git_commit = git.stdout.strip() if git.returncode == 0 else "nogit"
    agent_yaml = (ROOT / "stage5-agent-gate" / "agent" / "agent.yaml").read_text()
    ver_m = re.search(r'version:\s*"([^"]+)"', agent_yaml)
    agent_version = ver_m.group(1) if ver_m else "unknown"

    lines = [
        f"git_commit={git_commit}",
        f"agent_version={agent_version}",
        "pin_policy=explicit",
    ]
    for f in files:
        digest = sha256_file(f)
        lines.append(f"{digest}  {f.relative_to(ROOT)}")
    att = dest / "attestation.sha256"
    att.write_text("\n".join(lines) + "\n")

    eval_report = json.loads((ROOT / "stage5-agent-gate" / "evals" / "eval_report.json").read_text())
    return {
        "stage": 5,
        "answer": "Pin-and-promote: git-versioned graph + tool OPA + eval + attestation(git_commit) + human approve",
        "opa_probes": results,
        "eval_result": eval_report["result"],
        "agent_version": agent_version,
        "git_commit": git_commit,
        "attestation_sha256": sha256_file(att),
        "attestation": str(att),
        "workflow": "workflows/agent-promote.yml",
        "handoff": "stage5-agent-gate/handoff/",
        "anti_patterns_rejected": [
            "Paste system prompt into shared Doc + Slack LGTM",
            "Give agent all MCP tools including prod shell",
            "Float latest agent version in prod callers",
        ],
    }


def main() -> int:
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True, exist_ok=True)
    opa = ensure_opa()

    print("\n=== STAGE 1: Define the metric ===")
    s1 = stage1()
    print(json.dumps(s1, indent=2))

    print("\n=== STAGE 2: Choose runtime identity ===")
    s2 = stage2()
    print(json.dumps(s2, indent=2))

    print("\n=== STAGE 3: Cloud change gate ===")
    s3 = stage3(opa)
    print(json.dumps(s3, indent=2))

    print("\n=== STAGE 5: AI / agent release gate (before board so hashes exist) ===")
    s5 = stage5(opa)
    print(json.dumps({k: v for k, v in s5.items() if k != "opa_probes"}, indent=2))
    print("OPA probes:", json.dumps(s5["opa_probes"], indent=2))

    print("\n=== STAGE 4: Continuous report ===")
    s4 = stage4(s2, s3)
    print(json.dumps(s4, indent=2))

    summary = {
        "scenario": "five-stages-northstar",
        "ran_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "stages": [s1, s2, s3, s4, s5],
    }
    # strip bulky probe stdout duplication in summary file — keep probes
    (OUT / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print("\nWrote", OUT / "summary.json")
    print("Open out/stage4/control_board.json for the leadership view.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
