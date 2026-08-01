"""Collectors that ingest lab artifacts into the evidence lake."""

from __future__ import annotations

import json
import os
import subprocess
from typing import Any, Callable

from practice.evidence_lake.lake import EvidenceLake, ROOT, utc_now

CollectorFn = Callable[[EvidenceLake], dict[str, Any]]


def collect_public_evidence(lake: EvidenceLake) -> dict[str, Any]:
    run = lake.start_run("public_evidence", notes="Pass + fail public bundles")
    findings: list[dict[str, Any]] = []
    base = ROOT / "evidence" / "public"
    for label, rel in (
        ("signed_bundle", base / "signed-bundle" / "generated-evidence.tar.gz"),
        ("signed_bundle_sha", base / "signed-bundle" / "generated-evidence.tar.gz.sha256"),
        ("signed_failure", base / "signed-failure" / "generated-evidence.tar.gz"),
        ("signed_failure_sha", base / "signed-failure" / "generated-evidence.tar.gz.sha256"),
        ("signed_failure_preservation", base / "signed-failure" / "signed-failure-preservation.json"),
    ):
        if not rel.exists():
            findings.append({"severity": "missing", "artifact": label, "path": str(rel)})
            continue
        obj = lake.put_file(rel, meta={"kind": "public_evidence", "label": label})
        lake.attach_object(run, obj)
        findings.append({"severity": "ok", "artifact": label, "sha256": obj["sha256"]})
    status = "ok" if all(f["severity"] == "ok" for f in findings) else "degraded"
    return lake.finish_run(run, status=status, findings=findings)


def collect_framework_satisfaction(lake: EvidenceLake) -> dict[str, Any]:
    run = lake.start_run("framework_satisfaction", notes="SCF / KSI / AIUC bindings")
    path = ROOT / "mappings" / "framework-satisfaction.json"
    if not path.exists():
        env = {**os.environ, "PYTHONPATH": str(ROOT)}
        subprocess.run(
            ["python3", "-m", "practice.scf_mapper", "map", "--offline"],
            cwd=ROOT,
            env=env,
            check=False,
        )
    findings: list[dict[str, Any]] = []
    if not path.exists():
        findings.append({"severity": "missing", "artifact": "framework-satisfaction.json"})
        return lake.finish_run(run, status="fail", findings=findings)
    data = json.loads(path.read_text())
    obj = lake.put_json(data, meta={"kind": "framework_satisfaction"})
    lake.attach_object(run, obj)
    summary = data.get("summary") or {}
    findings.append(
        {
            "severity": "ok" if summary.get("scf_hubs_errors", 1) == 0 else "warn",
            "lab_controls": summary.get("lab_controls"),
            "scf_hubs_errors": summary.get("scf_hubs_errors"),
            "sha256": obj["sha256"],
        }
    )
    return lake.finish_run(run, status="ok", findings=findings)


def collect_assurance_graph(lake: EvidenceLake) -> dict[str, Any]:
    run = lake.start_run("assurance_graph", notes="Offline assurance graph verifier")
    script = ROOT / "scripts" / "verify-assurance-graph.sh"
    findings: list[dict[str, Any]] = []
    if not script.exists():
        findings.append({"severity": "missing", "artifact": "verify-assurance-graph.sh"})
        return lake.finish_run(run, status="fail", findings=findings)
    proc = subprocess.run(
        ["bash", str(script)],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )
    log = {
        "exit_code": proc.returncode,
        "stdout_tail": "\n".join(proc.stdout.splitlines()[-40:]),
        "stderr_tail": "\n".join(proc.stderr.splitlines()[-20:]),
        "verified": proc.returncode == 0 and "ASSURANCE GRAPH VERIFIED" in proc.stdout,
        "captured_at": utc_now(),
    }
    obj = lake.put_json(log, meta={"kind": "assurance_graph_run"})
    lake.attach_object(run, obj)
    findings.append(
        {
            "severity": "ok" if log["verified"] else "fail",
            "exit_code": proc.returncode,
            "sha256": obj["sha256"],
        }
    )
    return lake.finish_run(run, status="ok" if log["verified"] else "fail", findings=findings)


def collect_lab_control_catalog(lake: EvidenceLake) -> dict[str, Any]:
    run = lake.start_run("lab_control_catalog", notes="CTRL map + overlays")
    path = ROOT / "mappings" / "lab-control-scf.json"
    findings: list[dict[str, Any]] = []
    if not path.exists():
        findings.append({"severity": "missing", "path": str(path)})
        return lake.finish_run(run, status="fail", findings=findings)
    data = json.loads(path.read_text())
    obj = lake.put_json(data, meta={"kind": "lab_control_catalog"})
    lake.attach_object(run, obj)
    findings.append({"severity": "ok", "controls": len(data.get("lab_controls") or []), "sha256": obj["sha256"]})
    return lake.finish_run(run, status="ok", findings=findings)


COLLECTORS: dict[str, CollectorFn] = {
    "public_evidence": collect_public_evidence,
    "framework_satisfaction": collect_framework_satisfaction,
    "assurance_graph": collect_assurance_graph,
    "lab_control_catalog": collect_lab_control_catalog,
}
